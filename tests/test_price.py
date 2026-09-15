"""用 mock 数据测试取价与文案逻辑，不访问网络。"""

from __future__ import annotations

import pytest
import requests

from btc_price import answer, format_price, get_btc_price
from btc_price.price import PriceFetchError, parse_binance, parse_coingecko

COINGECKO_PAYLOAD = {"bitcoin": {"usd": 115432.5, "cny": 831000.25}}
BINANCE_PAYLOAD = {"symbol": "BTCUSDT", "price": "115500.10000000"}


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} error")

    def json(self):
        return self._payload


def fake_get(responses):
    """按 URL 前缀返回 mock 响应或抛出异常。"""

    def _get(url, **_kwargs):
        for prefix, result in responses.items():
            if prefix in url:
                if isinstance(result, Exception):
                    raise result
                return result
        raise AssertionError(f"未预期的请求：{url}")

    return _get


def test_parse_coingecko():
    assert parse_coingecko(COINGECKO_PAYLOAD) == (115432.5, 831000.25)


def test_parse_binance():
    assert parse_binance(BINANCE_PAYLOAD) == 115500.1


def test_get_btc_price_uses_coingecko(monkeypatch):
    monkeypatch.setattr(
        requests, "get", fake_get({"coingecko": FakeResponse(COINGECKO_PAYLOAD)})
    )

    price = get_btc_price()

    assert (price.usd, price.cny, price.source) == (115432.5, 831000.25, "CoinGecko")


def test_get_btc_price_falls_back_to_binance(monkeypatch):
    monkeypatch.setattr(
        requests,
        "get",
        fake_get(
            {
                "coingecko": FakeResponse({}, status_code=503),
                "binance": FakeResponse(BINANCE_PAYLOAD),
            }
        ),
    )

    price = get_btc_price()

    assert (price.usd, price.cny, price.source) == (115500.1, None, "Binance")


def test_get_btc_price_raises_when_all_sources_fail(monkeypatch):
    monkeypatch.setattr(
        requests,
        "get",
        fake_get(
            {
                "coingecko": requests.ConnectionError("网络不可达"),
                "binance": FakeResponse({}, status_code=451),
            }
        ),
    )

    with pytest.raises(PriceFetchError) as excinfo:
        get_btc_price()

    assert "CoinGecko" in str(excinfo.value)
    assert "Binance" in str(excinfo.value)


def test_format_price_shows_both_currencies(monkeypatch):
    monkeypatch.setattr(
        requests, "get", fake_get({"coingecko": FakeResponse(COINGECKO_PAYLOAD)})
    )

    text = format_price(get_btc_price())

    assert "$115,432.50" in text
    assert "￥831,000.25" in text
    assert "CoinGecko" in text


def test_answer_question(monkeypatch):
    monkeypatch.setattr(
        requests, "get", fake_get({"coingecko": FakeResponse(COINGECKO_PAYLOAD)})
    )

    assert "$115,432.50" in answer("BTC 现在多少钱")


def test_answer_unrelated_question():
    assert "BTC" in answer("今天天气怎么样")
