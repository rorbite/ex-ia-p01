"""Tests for news collectors and the POST /themes/{id}/collect endpoint.

All external API calls are mocked — no real network access needed.
"""

from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from app.services.collectors.base import CollectedItem, NewsCollector
from app.services.collectors.google import GoogleRSSCollector
from app.services.collectors.facebook import FacebookCollector
from app.services.collectors.twitter import TwitterCollector


# ---------------------------------------------------------------------------
# Unit: base interface
# ---------------------------------------------------------------------------


def test_collected_item_creation():
    item = CollectedItem(title="T", url="https://example.com", source="test")
    assert item.title == "T"
    assert item.published_at is None
    assert item.raw_data is None


def test_news_collector_is_abstract():
    with pytest.raises(TypeError):
        NewsCollector()  # type: ignore[abstract]


# ---------------------------------------------------------------------------
# Unit: GoogleRSSCollector (mock feedparser)
# ---------------------------------------------------------------------------


@patch("app.services.collectors.google.feedparser.parse")
def test_google_rss_collector(mock_parse):
    mock_parse.return_value = MagicMock(
        bozo=False,
        entries=[
            MagicMock(
                **{
                    "get.side_effect": lambda k, d=None: {
                        "title": "Notícia 1",
                        "link": "https://news.google.com/1",
                        "summary": "Resumo 1",
                        "source": {"title": "Folha", "href": "https://folha.uol.com.br"},
                    }.get(k, d),
                    "published_parsed": (2026, 3, 11, 10, 0, 0, 0, 0, 0),
                },
            ),
        ],
    )
    collector = GoogleRSSCollector()
    items = collector.collect("política")
    assert len(items) == 1
    assert items[0].title == "Notícia 1"
    assert items[0].source == "google"
    assert items[0].published_at is not None


@patch("app.services.collectors.google.feedparser.parse")
def test_google_rss_empty_feed(mock_parse):
    mock_parse.return_value = MagicMock(bozo=True, entries=[])
    collector = GoogleRSSCollector()
    items = collector.collect("nada")
    assert items == []


# ---------------------------------------------------------------------------
# Unit: FacebookCollector (mock httpx)
# ---------------------------------------------------------------------------


@patch("app.services.collectors.facebook.httpx.get")
def test_facebook_collector(mock_get):
    pages_resp = MagicMock()
    pages_resp.json.return_value = {
        "data": [{"id": "123", "name": "Página Política"}]
    }
    pages_resp.raise_for_status = MagicMock()

    feed_resp = MagicMock()
    feed_resp.json.return_value = {
        "data": [
            {
                "id": "123_456",
                "message": "Post sobre política nacional",
                "created_time": "2026-03-11T08:00:00+0000",
                "permalink_url": "https://facebook.com/123_456",
            }
        ]
    }
    feed_resp.raise_for_status = MagicMock()

    mock_get.side_effect = [pages_resp, feed_resp]

    collector = FacebookCollector(access_token="fake-token")
    items = collector.collect("política")
    assert len(items) == 1
    assert items[0].source == "facebook"
    assert "Post sobre política" in items[0].title


@patch.dict("os.environ", {"FACEBOOK_ACCESS_TOKEN": ""}, clear=False)
def test_facebook_collector_no_token():
    collector = FacebookCollector(access_token="")
    items = collector.collect("test")
    assert items == []


# ---------------------------------------------------------------------------
# Unit: TwitterCollector (mock httpx)
# ---------------------------------------------------------------------------


@patch("app.services.collectors.twitter.httpx.get")
def test_twitter_collector(mock_get):
    resp = MagicMock()
    resp.json.return_value = {
        "data": [
            {
                "id": "111",
                "text": "Tweet sobre economia brasileira #economia",
                "created_at": "2026-03-11T09:00:00Z",
                "author_id": "999",
            }
        ]
    }
    resp.raise_for_status = MagicMock()
    mock_get.return_value = resp

    collector = TwitterCollector(bearer_token="fake-bearer")
    items = collector.collect("economia")
    assert len(items) == 1
    assert items[0].source == "twitter"
    assert "economia" in items[0].content


@patch.dict("os.environ", {"TWITTER_BEARER_TOKEN": ""}, clear=False)
def test_twitter_collector_no_token():
    collector = TwitterCollector(bearer_token="")
    items = collector.collect("test")
    assert items == []


@patch("app.services.collectors.twitter.httpx.get")
def test_twitter_collector_api_error(mock_get):
    import httpx as _httpx

    resp = MagicMock()
    resp.status_code = 429
    resp.text = "Too Many Requests"
    mock_get.return_value.raise_for_status.side_effect = _httpx.HTTPStatusError(
        "rate limit", request=MagicMock(), response=resp
    )

    collector = TwitterCollector(bearer_token="fake-bearer")
    items = collector.collect("test")
    assert items == []


# ---------------------------------------------------------------------------
# Integration: POST /themes/{id}/collect  (mock collectors)
# ---------------------------------------------------------------------------

FAKE_ITEMS = [
    CollectedItem(
        title="Fake News",
        url="https://example.com/1",
        source="google",
        published_at=datetime(2026, 3, 11, tzinfo=timezone.utc),
        content="Fake content",
    ),
]


def _setup_theme_with_channel(client, channel_type="google"):
    theme = client.post("/themes", json={"name": "TestTema"}).json()
    channel = client.post(
        "/channels", json={"name": f"Ch-{channel_type}", "channel_type": channel_type}
    ).json()
    client.post(f"/themes/{theme['id']}/channels/{channel['id']}")
    return theme["id"], channel["id"]


@patch("app.services.collectors.registry._COLLECTORS")
def test_collect_news_endpoint(mock_collectors, client):
    mock_collector = MagicMock(spec=NewsCollector)
    mock_collector.collect.return_value = FAKE_ITEMS
    mock_collectors.get.return_value = mock_collector

    tid, _ = _setup_theme_with_channel(client)
    resp = client.post(f"/themes/{tid}/collect")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["title"] == "Fake News"
    assert data[0]["source"] == "google"
    assert data[0]["theme_id"] == tid


def test_collect_news_theme_not_found(client):
    resp = client.post("/themes/9999/collect")
    assert resp.status_code == 404


def test_collect_news_no_channels(client):
    theme = client.post("/themes", json={"name": "Empty"}).json()
    resp = client.post(f"/themes/{theme['id']}/collect")
    assert resp.status_code == 400


@patch("app.services.collectors.registry._COLLECTORS")
def test_collect_and_list_news(mock_collectors, client):
    mock_collector = MagicMock(spec=NewsCollector)
    mock_collector.collect.return_value = FAKE_ITEMS
    mock_collectors.get.return_value = mock_collector

    tid, _ = _setup_theme_with_channel(client)
    client.post(f"/themes/{tid}/collect")

    resp = client.get(f"/themes/{tid}/news")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["title"] == "Fake News"


def test_list_news_theme_not_found(client):
    resp = client.get("/themes/9999/news")
    assert resp.status_code == 404


def test_list_news_empty(client):
    theme = client.post("/themes", json={"name": "NoNews"}).json()
    resp = client.get(f"/themes/{theme['id']}/news")
    assert resp.status_code == 200
    assert resp.json() == []
