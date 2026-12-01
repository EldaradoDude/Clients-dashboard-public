import pytest

from viewer.trades import normalize_c2_trade, normalize_trade, quote_buckets, summarize


def test_normalize_gate_trade():
    trade = normalize_trade({
        "side": "BUY", "price": "0.5", "amount": "10", "fee": "0.01", "fee_currency": "USDT",
        "role": "Maker", "order_id": 12345678901234567890, "id": 7,
    })
    assert trade["side"] == "buy"
    assert trade["role"] == "maker"
    assert trade["price"] == 0.5
    assert trade["quote"] == pytest.approx(5.0)  # price * amount when the venue has none
    assert trade["order_id"] == "12345678901234567890"  # ids stay exact as strings
    assert trade["trade_id"] == "7"


def test_normalize_boolean_side_and_role():
    trade = normalize_trade({"isBuyer": False, "isMaker": True, "price": 1, "qty": 2, "quoteQty": 2})
    assert trade["side"] == "sell"
    assert trade["role"] == "maker"
    assert trade["quote"] == 2.0


def test_normalize_missing_fields_are_none():
    assert all(value is None for value in normalize_trade({}).values())


def test_normalize_c2_trade_uses_price_times_qty_when_quote_is_zero():
    trade = normalize_c2_trade({
        "side": "SELL", "price": 2.0, "qty": 3.0, "quote_qty": 0, "maker": None,
        "fee": 0.1, "fee_asset": "USDT", "order_id": "", "trade_id": "t1",
    })
    assert trade["side"] == "sell"
    assert trade["quote"] == 6.0
    assert trade["role"] is None
    assert trade["order_id"] is None
    assert trade["trade_id"] == "t1"


def _trade(time_ms, side, price, amount, fee=0.0, fee_currency="USDT"):
    return {"time_ms": time_ms, "side": side, "price": price, "amount": amount,
            "quote": price * amount, "fee": fee, "fee_currency": fee_currency}


TRADES = [
    _trade(1_000, "buy", 1.0, 10.0, fee=0.1),
    _trade(30_000, "sell", 2.0, 5.0, fee=0.2),
    _trade(70_000, "sell", 3.0, 1.0, fee=1.0, fee_currency="CP"),
]


def test_summarize():
    summary = summarize(TRADES)
    assert summary["count"] == 3
    assert summary["buy_count"] == 1
    assert summary["sell_amount"] == 6.0
    assert summary["sell_quote"] == 13.0
    assert summary["fees"] == {"USDT": pytest.approx(0.3), "CP": 1.0}
    assert summary["last_price"] == 3.0


def test_summarize_empty():
    summary = summarize([])
    assert summary["count"] == 0
    assert summary["last_price"] is None


def test_quote_buckets():
    buckets = quote_buckets(TRADES, 60_000, ["USDT", "CP"])
    assert buckets == [
        [0, 10.0, 10.0, 2, 5.0, 10.0, 2.0, pytest.approx(0.3), 0.0],
        [60_000, 3.0, 0.0, 1, 1.0, 0.0, 3.0, 0.0, 1.0],
    ]
