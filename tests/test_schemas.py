import pytest
from pydantic import ValidationError

from viewer.schemas import MAX_ACCOUNTS, AccountQuery, MarketQuery


def test_market_query_requires_start_before_end():
    with pytest.raises(ValidationError):
        MarketQuery(venue="gate", symbol="CP_USDT", start=2, end=1)


def test_market_query_strips_and_rejects_blank():
    assert MarketQuery(venue=" gate ", symbol="CP_USDT", start=1, end=2).venue == "gate"
    with pytest.raises(ValidationError):
        MarketQuery(venue="  ", symbol="CP_USDT", start=1, end=2)


def test_account_query_parses_and_dedupes_accounts():
    query = AccountQuery(account=["gate:a", "mexc:b", "gate:a"], symbol="CPUSDT", start=1, end=2)
    assert query.accounts == [("gate", "a"), ("mexc", "b")]


@pytest.mark.parametrize("account", ["gate", "gate:", ":a"])
def test_account_query_rejects_malformed_account(account):
    with pytest.raises(ValidationError):
        AccountQuery(account=[account], symbol="CPUSDT", start=1, end=2)


def test_account_query_limits_account_count():
    accounts = [f"gate:a{i}" for i in range(MAX_ACCOUNTS + 1)]
    with pytest.raises(ValidationError):
        AccountQuery(account=accounts, symbol="CPUSDT", start=1, end=2)
