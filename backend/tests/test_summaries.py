"""Tests for the Summarizer interface, OpenAISummarizer, and summary endpoints.

All OpenAI API calls are mocked — no real network access needed.
"""

from unittest.mock import MagicMock, patch

import pytest

from app.services.summarizer.base import Summarizer
from app.services.summarizer.llm import OpenAISummarizer


# ---------------------------------------------------------------------------
# Unit: base interface
# ---------------------------------------------------------------------------


def test_summarizer_is_abstract():
    with pytest.raises(TypeError):
        Summarizer()  # type: ignore[abstract]


# ---------------------------------------------------------------------------
# Unit: OpenAISummarizer (mock openai client)
# ---------------------------------------------------------------------------


def test_openai_summarizer_empty_news():
    s = OpenAISummarizer(api_key="fake")
    result = s.summarize("Política", [])
    assert "Nenhuma notícia" in result


@patch("app.services.summarizer.llm.OpenAI")
def test_openai_summarizer_calls_api(mock_openai_cls):
    mock_client = MagicMock()
    mock_openai_cls.return_value = mock_client

    mock_choice = MagicMock()
    mock_choice.message.content = "Resumo gerado pelo LLM."
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[mock_choice]
    )

    s = OpenAISummarizer(api_key="sk-fake", model="gpt-4o-mini")
    result = s.summarize("Economia", ["Notícia 1", "Notícia 2"])

    assert result == "Resumo gerado pelo LLM."
    mock_client.chat.completions.create.assert_called_once()
    call_kwargs = mock_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["model"] == "gpt-4o-mini"
    assert len(call_kwargs["messages"]) == 2


@patch.dict("os.environ", {"OPENAI_API_KEY": ""}, clear=False)
def test_openai_summarizer_no_key():
    s = OpenAISummarizer(api_key="")
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        s.summarize("Test", ["Some news"])


# ---------------------------------------------------------------------------
# Integration: POST /themes/{id}/summarize & GET /themes/{id}/summaries
# ---------------------------------------------------------------------------


def _create_theme_with_news(client):
    """Helper: create a theme and manually insert news via the DB."""
    theme = client.post("/themes", json={"name": "SumTest"}).json()
    tid = theme["id"]

    channel = client.post(
        "/channels",
        json={"name": "Ch-google", "channel_type": "google"},
    ).json()
    client.post(f"/themes/{tid}/channels/{channel['id']}")

    from app.models.news_item import NewsItem
    from app.database import get_db
    from app.main import app

    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    for i in range(3):
        db.add(
            NewsItem(
                title=f"News {i}",
                url=f"https://example.com/{i}",
                source="google",
                content=f"Content of news {i}",
                theme_id=tid,
                channel_id=channel["id"],
            )
        )
    db.commit()
    return tid


@patch("app.api.themes._summarizer")
def test_summarize_theme(mock_summarizer, client):
    mock_summarizer.summarize.return_value = "Resumo mockado."
    tid = _create_theme_with_news(client)

    resp = client.post(f"/themes/{tid}/summarize")
    assert resp.status_code == 200
    data = resp.json()
    assert data["text"] == "Resumo mockado."
    assert data["theme_id"] == tid
    assert len(data["news_item_ids"]) == 3

    mock_summarizer.summarize.assert_called_once()
    call_args = mock_summarizer.summarize.call_args
    assert call_args[0][0] == "SumTest"
    assert len(call_args[0][1]) == 3


@patch("app.api.themes._summarizer")
def test_summarize_and_list_summaries(mock_summarizer, client):
    mock_summarizer.summarize.return_value = "Resumo 1"
    tid = _create_theme_with_news(client)

    client.post(f"/themes/{tid}/summarize")

    mock_summarizer.summarize.return_value = "Resumo 2"
    client.post(f"/themes/{tid}/summarize")

    resp = client.get(f"/themes/{tid}/summaries")
    assert resp.status_code == 200
    summaries = resp.json()
    assert len(summaries) == 2
    texts = {s["text"] for s in summaries}
    assert "Resumo 1" in texts
    assert "Resumo 2" in texts


def test_summarize_theme_not_found(client):
    resp = client.post("/themes/9999/summarize")
    assert resp.status_code == 404


def test_summarize_no_news(client):
    theme = client.post("/themes", json={"name": "EmptyTheme"}).json()
    resp = client.post(f"/themes/{theme['id']}/summarize")
    assert resp.status_code == 400


@patch("app.api.themes._summarizer")
def test_summarize_service_error(mock_summarizer, client):
    mock_summarizer.summarize.side_effect = RuntimeError("LLM down")
    tid = _create_theme_with_news(client)

    resp = client.post(f"/themes/{tid}/summarize")
    assert resp.status_code == 502


def test_list_summaries_theme_not_found(client):
    resp = client.get("/themes/9999/summaries")
    assert resp.status_code == 404


def test_list_summaries_empty(client):
    theme = client.post("/themes", json={"name": "NoSummaries"}).json()
    resp = client.get(f"/themes/{theme['id']}/summaries")
    assert resp.status_code == 200
    assert resp.json() == []
