from datetime import datetime, timedelta, timezone

import pytest

from viewer.config import QueryConfig, load_config, to_ms

JAN_1_MS = 1_767_225_600_000  # 2026-01-01 00:00:00 UTC


def test_to_ms_accepts_int_iso_and_datetime():
    assert to_ms(JAN_1_MS) == JAN_1_MS
    assert to_ms("2026-01-01 00:00:00") == JAN_1_MS  # naive = UTC
    assert to_ms("2026-01-01T02:00:00+02:00") == JAN_1_MS
    assert to_ms(datetime(2026, 1, 1, tzinfo=timezone.utc)) == JAN_1_MS


def test_to_ms_rejects_bool():
    with pytest.raises(TypeError):
        to_ms(True)


def test_time_range_with_lookback():
    cfg = QueryConfig(end=JAN_1_MS, lookback=timedelta(minutes=5))
    assert cfg.time_range_ms() == (JAN_1_MS - 5 * 60_000, JAN_1_MS)


def test_time_range_without_start_or_lookback_is_open():
    assert QueryConfig(end=JAN_1_MS).time_range_ms() == (None, JAN_1_MS)


def test_time_range_rejects_start_after_end():
    with pytest.raises(ValueError):
        QueryConfig(start=JAN_1_MS + 1, end=JAN_1_MS).time_range_ms()


def test_load_config_maps_lookback_minutes(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"symbols": ["CP_USDT"], "lookback_minutes": 30}', encoding="utf-8")
    cfg = load_config(path)
    assert cfg.symbols == ["CP_USDT"]
    assert cfg.lookback == timedelta(minutes=30)


def test_load_config_rejects_unknown_keys(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"nope": 1}', encoding="utf-8")
    with pytest.raises(ValueError, match="nope"):
        load_config(path)
