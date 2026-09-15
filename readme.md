# BTC 当前价格查询助手

用户提问时返回当前 BTC 价格（USD / CNY + 取价时间）。行情优先取 CoinGecko，失败时回退到 Binance。

## 安装

```bash
pip install -r requirements.txt
```

## 运行

命令行执行一次，打印当前价格：

```bash
python -m btc_price
```

输出示例：

```
BTC 当前价格：$115,432.50 / ￥831,000.25（数据源 CoinGecko，取价时间 2026-09-15 08:52:31 UTC）
```

直接问一句话（问答入口的命令行形式）：

```bash
python -m btc_price "BTC 现在多少钱"
```

在代码里接聊天界面：

```python
from btc_price import answer

print(answer("BTC 现在多少钱"))
```

`answer()` 查不到价格时返回可直接展示给用户的错误文案；`get_btc_price()` 则在所有行情源都失败时抛出 `PriceFetchError`，命令行会打印到 stderr 并以退出码 1 结束。

## 测试

单元测试使用 mock 数据，不访问网络：

```bash
pip install pytest
python -m pytest
```

## 说明

Binance 没有 BTC/CNY 交易对，因此回退到 Binance 时只返回 USD 价格，CNY 显示为暂无。
