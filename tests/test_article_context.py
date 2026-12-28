from types import SimpleNamespace

import pytest
import requests

from agents import trend_hunter
from agents.solar_creator import SolarContentCreatorAgent, select_news
from agents.trend_hunter import TrendHunterAgent
from config import Config
from pipeline import get_source_note

TRENDS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<rss xmlns:ht="https://trends.google.com/trending/rss" version="2.0"><channel><item>
<title>달 착륙</title><ht:approx_traffic>200+</ht:approx_traffic><pubDate>오늘</pubDate>
<ht:news_item><ht:news_item_title>첫 기사 &amp;apos;제목&amp;apos;</ht:news_item_title><ht:news_item_snippet/>
<ht:news_item_url>https://news.test/1?a=1&amp;b=2</ht:news_item_url><ht:news_item_source>가 신문</ht:news_item_source></ht:news_item>
<ht:news_item><ht:news_item_title>둘째 기사</ht:news_item_title><ht:news_item_snippet/>
<ht:news_item_url>https://news.test/2</ht:news_item_url><ht:news_item_source>나 신문</ht:news_item_source></ht:news_item>
</item></channel></rss>""".encode()

NEWS_XML = """<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><item>
<title>검색 기사 - 다 신문</title><link>https://news.google.test/x</link>
<description>&lt;a href="x"&gt;검색 기사&lt;/a&gt;&amp;nbsp;&amp;nbsp;&lt;font&gt;다 신문&lt;/font&gt;</description>
<source url="https://da.test">다 신문</source></item></channel></rss>""".encode()


class FakeResponse:
    def __init__(self, body=b"", status=200, content_type="text/html"):
        self.content, self.status, self.headers = body, status, {"Content-Type": content_type}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError(str(self.status))

    def iter_content(self, size):
        yield self.content


@pytest.fixture
def pages(monkeypatch):
    responses = {}

    def fake_get(url, **kwargs):
        for part, response in responses.items():
            if part in url:
                return response
        raise requests.ConnectionError(url)

    monkeypatch.setattr(trend_hunter.requests, "get", fake_get)
    return responses


def page(description, encoding="utf-8"):
    return f'<html><head><meta charset="{encoding}"><meta property="og:description" content="{description}"></head>'.encode(encoding)


def test_all_trend_articles_are_read_with_descriptions(pages):
    pages["trends.google"] = FakeResponse(TRENDS_XML)
    pages["news.test/1?a=1&b=2"] = FakeResponse(page("아폴로 16호 &quot;요약&quot;"))
    pages["news.test/2"] = FakeResponse(status=403)
    topic = TrendHunterAgent().fetch_trending_topics(limit=1)[0]
    first, second = topic["news_items"]
    assert (topic["keyword"], topic["approx_traffic"]) == ("달 착륙", "200+")
    assert first["title"] == "첫 기사 '제목'" and first["source"] == "가 신문"
    assert first["snippet"] == '아폴로 16호 "요약"'
    assert second["title"] == "둘째 기사" and second["snippet"] == ""
    assert "is_sample" not in topic


def test_euc_kr_page_is_decoded(pages):
    pages["news.test"] = FakeResponse(page("한글 요약", "euc-kr"))
    assert TrendHunterAgent()._fetch_description("https://news.test/k") == "한글 요약"


def test_non_http_url_is_ignored(pages):
    assert TrendHunterAgent()._fetch_description("file:///etc/passwd") == ""


def test_trend_failure_is_marked_as_sample(pages):
    topics = TrendHunterAgent().fetch_trending_topics()
    assert topics and all(t["is_sample"] for t in topics)
    assert "예시 주제" in get_source_note(topics[0], [])


def test_search_result_repeating_title_is_not_a_snippet(pages):
    pages["news.google.com"] = FakeResponse(NEWS_XML)
    article = TrendHunterAgent().search_news_for_keyword("검색")[0]
    assert article["source"] == "다 신문"
    assert article["snippet"] == ""


def test_select_news_removes_duplicates_and_prefers_snippets():
    topic = {"news_items": [{"title": "", "snippet": ""}, {"title": "가", "source": "A"}, {"title": "나", "snippet": "내용"}]}
    extra = [{"title": "나 - B", "source": "B"}, {"title": "다 - C", "source": "C"}]
    assert [n["title"] for n in select_news(topic, extra)] == ["나", "가", "다 - C"]


def test_source_note():
    assert "사실을 확인" in get_source_note({"news_items": [{"title": "제목만"}]}, [])
    assert get_source_note({"news_items": [{"title": "가", "snippet": "내용"}]}, []) == ""


def test_article_content_reaches_the_model(monkeypatch):
    monkeypatch.setattr(Config, "UPSTAGE_API_KEY", "")
    sent = []

    def create(**kwargs):
        sent.append(kwargs["messages"][1]["content"])
        reply = '{"title": "글", "content_markdown": "본문"}'
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=reply))])

    agent = SolarContentCreatorAgent()
    agent.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    agent.generate_blog_post({"keyword": "주제", "news_items": [{"title": "가", "snippet": "핵심 내용", "source": "가 신문"}]}, [{"title": "나"}])
    assert "핵심 내용" in sent[0] and "가 신문" in sent[0]
    assert "제목만 확인됨" in sent[0] and "사실 관계 규칙" in sent[0]
    assert "기사 제목을 그대로 쓰지" in sent[0]
