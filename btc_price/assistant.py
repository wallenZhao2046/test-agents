"""问答入口：输入一句自然语言提问，输出价格文案。"""

from __future__ import annotations

from .price import BtcPrice, PriceFetchError, get_btc_price

BTC_KEYWORDS = ("btc", "bitcoin", "比特币")


def format_price(price: BtcPrice) -> str:
    cny = f"￥{price.cny:,.2f}" if price.cny is not None else "￥暂无（回退数据源不提供 CNY）"
    return (
        f"BTC 当前价格：${price.usd:,.2f} / {cny}"
        f"（数据源 {price.source}，取价时间 {price.fetched_at:%Y-%m-%d %H:%M:%S %Z}）"
    )


def answer(question: str) -> str:
    if not any(keyword in question.lower() for keyword in BTC_KEYWORDS):
        return "我只会查 BTC 当前价格，可以这样问我：「BTC 现在多少钱」。"

    try:
        return format_price(get_btc_price())
    except PriceFetchError as exc:
        return f"暂时查不到 BTC 价格：{exc}"
