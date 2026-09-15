"""命令行入口：执行一次即打印当前 BTC 价格。"""

from __future__ import annotations

import sys

from .assistant import answer, format_price
from .price import PriceFetchError, get_btc_price


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv

    if argv:
        print(answer(" ".join(argv)))
        return 0

    try:
        print(format_price(get_btc_price()))
    except PriceFetchError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
