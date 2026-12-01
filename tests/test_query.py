import pytest

from viewer.query import build_activity_query, build_l2_query, is_userdata_account, pair_key, split_pair


@pytest.mark.parametrize("symbol", ["CP_USDT", "CP-USDT", "CPUSDT", "cp_usdt"])
def test_pair_key(symbol):
    assert pair_key(symbol) == "CPUSDT"


@pytest.mark.parametrize(
    ("symbol", "expected"),
    [
        ("CP_USDT", ("CP", "USDT")),
        ("ADA-USDT", ("ADA", "USDT")),
        ("EMBLEMUSDT", ("EMBLEM", "USDT")),
        ("ABCFDUSD", ("ABC", "FDUSD")),  # the longest quote wins over USD
    ],
)
def test_split_pair(symbol, expected):
    assert split_pair(symbol) == expected


def test_split_pair_unknown_quote():
    with pytest.raises(ValueError):
        split_pair("ABCXYZ")


def test_is_userdata_account():
    assert is_userdata_account("client2-mexc")
    assert not is_userdata_account("mm-main")


def test_l2_query_binds_filters_as_parameters(cfg):
    cfg.venues = ["gate"]
    cfg.symbols = ["CP_USDT"]
    sql, params = build_l2_query(cfg, descending=True)
    assert "{venue:Array(String)}" in sql
    assert "{symbol:Array(String)}" in sql
    assert "CP_USDT" not in sql  # values are never formatted into the SQL
    assert params["venue"] == ["gate"]
    assert params["end_ms"] - params["start_ms"] == 3_600_000
    assert sql.endswith("DESC LIMIT 100000")


def test_l2_query_rejects_unknown_columns(cfg):
    cfg.l2_columns = ["venue", "evil; DROP TABLE x"]
    with pytest.raises(ValueError, match="Unknown columns"):
        build_l2_query(cfg)


def test_l2_query_rejects_bad_time_column(cfg):
    cfg.l2_time_column = "ingested_at"
    with pytest.raises(ValueError):
        build_l2_query(cfg)


def test_activity_query_account_symbols(cfg):
    cfg.account_symbols = [["gate", "acc1", "CP_USDT"]]
    sql, params = build_activity_query(cfg)
    assert "(venue, account, symbol) IN {account_symbols:Array(Tuple(String, String, String))}" in sql
    assert params["account_symbols"] == [("gate", "acc1", "CP_USDT")]
