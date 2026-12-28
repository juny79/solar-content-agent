import os

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

import pipeline
from config import Config

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")
ENV_KEY = "dummy-env-key-for-test"


@pytest.fixture
def used_keys(monkeypatch):
    """실제 .env와 API를 쓰지 않도록 막고, 파이프라인에 전달된 키를 기록"""
    keys = []

    class FakeOrchestrator:
        def __init__(self, api_key=None):
            keys.append(api_key)

    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: True)
    monkeypatch.setenv("UPSTAGE_API_KEY", ENV_KEY)
    monkeypatch.setattr(Config, "UPSTAGE_API_KEY", ENV_KEY)
    monkeypatch.setattr(pipeline, "SolarContentOrchestrator", FakeOrchestrator)
    return keys


def run_app():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception
    return app


def test_env_api_key_is_not_sent_to_browser(used_keys):
    app = run_app()
    sent = [str(getattr(el, "proto", "")) for block in (app.main, app.sidebar) for el in block]
    assert any("Upstage API Key" in proto for proto in sent)
    assert not any(ENV_KEY in proto for proto in sent)


def test_env_api_key_is_used_when_input_is_empty(used_keys):
    run_app()
    assert used_keys[-1] == ENV_KEY


def test_typed_api_key_takes_precedence(used_keys):
    app = run_app()
    app.sidebar.text_input[0].set_value(" typed-key ").run()
    assert not app.exception
    assert used_keys[-1] == "typed-key"
