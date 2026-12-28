import json
import os
import sys
from types import SimpleNamespace

import pytest

import main
import pipeline
from agents.omni_channel import OmniChannelAgent
from agents.solar_creator import SolarContentCreatorAgent
from config import Config
from pipeline import SolarContentOrchestrator
from publishers.wordpress_publisher import WordPressPublisher

TOPIC = {"keyword": "테스트 주제", "summary": "요약", "news_items": []}
BLOG = {"title": "AI 글", "content_markdown": "## 1. 본문", "tags": ["AI"], "category": "IT"}
MULTI = {"threads_x_thread": ["글"], "instagram_card_news": [], "shortform_video_script": []}


def fake_client(reply):
    """Solar API 대신 정해진 응답을 주거나 예외를 내는 클라이언트"""
    def create(**kwargs):
        if isinstance(reply, Exception):
            raise reply
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=reply))])
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


@pytest.fixture
def make_orchestrator(monkeypatch, tmp_path):
    monkeypatch.setattr(Config, "UPSTAGE_API_KEY", "")

    def make(blog_reply, multi_reply):
        orch = SolarContentOrchestrator()
        orch.trend_agent.search_news_for_keyword = lambda keyword, limit=3: []
        orch.solar_creator.client = fake_client(blog_reply)
        orch.omni_channel.client = fake_client(multi_reply)
        orch.md_publisher.output_dir = str(tmp_path)
        return orch
    return make


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def test_ai_content_is_not_marked(make_orchestrator):
    result = make_orchestrator(json.dumps(BLOG), json.dumps(MULTI)).run_pipeline_for_topic(TOPIC)
    assert result["fallback_notes"] == []
    assert result["blog_post"]["title"] == "AI 글"
    assert 'generation_status: "ai"' in read(result["saved_files"]["blog_file"])


def test_api_failure_is_marked_without_error_detail(make_orchestrator):
    error = RuntimeError("secret-detail")
    result = make_orchestrator(error, error).run_pipeline_for_topic(TOPIC)
    assert len(result["fallback_notes"]) == 2
    assert "RuntimeError" in result["fallback_notes"][0]
    assert 'generation_status: "template"' in read(result["saved_files"]["blog_file"])
    assert "발행 금지" in read(result["saved_files"]["sns_file"])
    saved = read(result["saved_files"]["meta_file"])
    assert json.loads(saved)["blog_post"]["is_fallback"] is True
    assert "secret-detail" not in saved


def test_only_failed_part_is_marked(make_orchestrator):
    result = make_orchestrator(json.dumps(BLOG), RuntimeError()).run_pipeline_for_topic(TOPIC)
    assert len(result["fallback_notes"]) == 1
    assert result["fallback_notes"][0].startswith("SNS")


@pytest.mark.parametrize("reply", ["{}", "[]", "not json", '{"title": "제목만"}'])
def test_unusable_reply_is_marked(monkeypatch, reply):
    monkeypatch.setattr(Config, "UPSTAGE_API_KEY", "")
    creator, omni = SolarContentCreatorAgent(), OmniChannelAgent()
    creator.client = omni.client = fake_client(reply)
    assert creator.generate_blog_post(TOPIC)["is_fallback"] is True
    assert omni.convert_to_multi_channel(BLOG)["is_fallback"] is True


def test_missing_key_is_reported(monkeypatch):
    monkeypatch.setattr(Config, "UPSTAGE_API_KEY", "")
    assert SolarContentCreatorAgent().generate_blog_post(TOPIC)["fallback_reason"] == "API 키 미설정"


def test_wordpress_refuses_template(monkeypatch):
    sent = []

    def fake_post(*args, **kwargs):
        sent.append(kwargs["json"]["title"])
        return SimpleNamespace(status_code=201, json=lambda: {"id": 1, "link": "x"})

    monkeypatch.setattr("publishers.wordpress_publisher.requests.post", fake_post)
    wp = WordPressPublisher("https://wp.test", "user", "pass")
    assert wp.publish_post({**BLOG, "is_fallback": True})["status"] == "skipped"
    assert wp.publish_post({**BLOG, "is_fallback": False})["status"] == "success"
    assert sent == ["AI 글"]


@pytest.mark.parametrize("failed", [True, False])
def test_cli_message(monkeypatch, make_orchestrator, capsys, failed):
    blog = RuntimeError() if failed else json.dumps(BLOG)
    orch = make_orchestrator(blog, json.dumps(MULTI))
    monkeypatch.setattr(main, "SolarContentOrchestrator", lambda: orch)
    monkeypatch.setattr(sys, "argv", ["main.py", "--keyword", "테스트"])
    main.main()
    out = capsys.readouterr().out
    assert ("[주의]" in out) is failed
    assert ("[성공]" in out) is not failed


@pytest.mark.parametrize("failed", [True, False])
def test_dashboard_message(monkeypatch, make_orchestrator, failed):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    blog = RuntimeError() if failed else json.dumps(BLOG)
    orch = make_orchestrator(blog, json.dumps(MULTI))
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: True)
    monkeypatch.setenv("UPSTAGE_API_KEY", "dummy")
    monkeypatch.setattr(pipeline, "SolarContentOrchestrator", lambda api_key=None: orch)
    app_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")

    app = AppTest.from_file(app_path, default_timeout=30).run()
    app.sidebar.radio[0].set_value("직접 키워드 입력").run()
    app.sidebar.text_input[1].set_value("테스트").run()
    app.sidebar.button[0].click().run()

    assert not app.exception
    assert any("템플릿입니다" in w.value for w in app.warning) is failed
    assert any("저장 완료" in s.value for s in app.success) is not failed
