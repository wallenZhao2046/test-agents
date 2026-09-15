"""取价：优先 CoinGecko，失败时回退到 Binance。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import requests

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"
BINANCE_URL = "https://api.binance.com/api/v3/ticker/price"
TIMEOUT_SECONDS = 10


class PriceFetchError(RuntimeError):
    """所有行情源都没能返回可用价格。"""


@dataclass(frozen=True)
class BtcPrice:
    usd: float
    cny: float | None
    source: str
    fetched_at: datetime


def parse_coingecko(payload: dict) -> tuple[float, float]:
    quote = payload["bitcoin"]
    return float(quote["usd"]), float(quote["cny"])


def parse_binance(payload: dict) -> float:
    return float(payload["price"])


def get_btc_price() -> BtcPrice:
    failures = []

    try:
        response = requests.get(
            COINGECKO_URL,
            params={"ids": "bitcoin", "vs_currencies": "usd,cny"},
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        usd, cny = parse_coingecko(response.json())
        return BtcPrice(usd=usd, cny=cny, source="CoinGecko", fetched_at=_now())
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        failures.append(f"CoinGecko {exc.__class__.__name__}: {exc}")

    try:
        response = requests.get(
            BINANCE_URL,
            params={"symbol": "BTCUSDT"},
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        # Binance 没有 BTC/CNY 交易对，回退时只给 USD（USDT 近似 USD）。
        return BtcPrice(
            usd=parse_binance(response.json()),
            cny=None,
            source="Binance",
            fetched_at=_now(),
        )
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        failures.append(f"Binance {exc.__class__.__name__}: {exc}")

    raise PriceFetchError("取价失败，两个行情源都不可用：" + "；".join(failures))


def _now() -> datetime:
    return datetime.now().astimezone()
