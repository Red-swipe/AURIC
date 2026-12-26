from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PATH = ROOT / "config" / "settings.yaml"


def load_settings():
    with SETTINGS_PATH.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    assert isinstance(data, dict), "settings.yaml must contain a mapping"
    return data


def test_scope():
    settings = load_settings()
    scope = settings["scope"]
    assert scope["symbol"] == "XAUUSD"
    assert scope["entry_timeframe"] == "M5"
    assert scope["bias_timeframes"] == ["H4", "D1"]


def test_time_window_and_sessions():
    settings = load_settings()
    london = settings["time"]["london_window"]
    assert london["centre"] == "08:00"
    assert london["timezone"] == "Europe/London"
    assert london["tolerance_minutes"] == 20
    assert london["start"] == "07:40"
    assert london["end"] == "08:20"

    asian = settings["time"]["asian_range"]
    assert asian["start_time"] == "00:00"
    assert asian["start_timezone"] == "UTC"
    assert asian["end_time"] == "07:40"
    assert asian["end_timezone"] == "Europe/London"

    rollover = settings["time"]["trading_day_rollover"]
    assert rollover["time"] == "17:00"
    assert rollover["timezone"] == "America/New_York"
    assert settings["time"]["trade_counter_reset_timezone"] == "Europe/London"


def test_candles_and_swings():
    settings = load_settings()
    candles = settings["candles"]
    assert candles["source_timeframe"] == "M1"
    assert candles["built_timeframes"] == ["M5", "H4", "D1"]
    assert candles["swing_candles_each_side"] == 2
    assert settings["bias"]["swing_count"] == 2


def test_daily_filters():
    settings = load_settings()
    filters = settings["daily_filters"]
    assert filters["asian_max_gap_minutes"] == 5
    assert filters["asian_ranging_max_ratio"] == 0.50
    assert filters["max_spread_usd"] == 0.50


def test_entry_rules():
    settings = load_settings()
    entry = settings["entry"]
    assert entry["sweep"]["min_distance_usd"] == 0.30
    assert entry["reclaim_within_candles"] == 2
    assert entry["rejection"]["wick_min_pct"] == 50
    assert entry["rejection"]["close_zone"] == "outer_third"
    assert entry["trigger_deadline"]["time"] == "09:00"
    assert entry["trigger_deadline"]["timezone"] == "Europe/London"
    assert entry["entry_moment"] == "next_m1_open"


def test_stop_target_and_exit():
    settings = load_settings()
    stop = settings["stop_and_target"]
    assert stop["stop_buffer_usd"] == 0.50
    assert stop["stop_distance_min_usd"] == 1.50
    assert stop["stop_distance_max_usd"] == 15.00
    assert stop["min_reward_to_risk"] == 2.0
    assert stop["max_target_r"] == 4
    assert stop["time_exit"]["time"] == "16:00"
    assert stop["time_exit"]["timezone"] == "America/New_York"


def test_risk():
    settings = load_settings()
    risk = settings["risk"]
    assert risk["risk_per_trade_pct"] == 0.5
    assert risk["max_trades_per_day"] == 2
    assert risk["max_open_positions"] == 1
    assert risk["daily_loss_stop_pct"] == 1
    assert risk["drawdown_kill_switch_pct"] == 10


def test_recorded_flags():
    settings = load_settings()
    flags = settings["recorded_flags"]
    assert flags["fib"]["min_retracement_pct"] == 50
    assert flags["fib"]["max_retracement_pct"] == 66
    assert flags["fvg"]["lookback_candles"] == 2
    assert flags["order_block"]["atr_period"] == 14
    assert flags["order_block"]["range_multiple"] == 1.5


def test_variants():
    settings = load_settings()
    variants = settings["variants"]
    assert variants["v1_fixed_window"]["time"] == "12:00"
    assert variants["v1_fixed_window"]["timezone"] == "Asia/Karachi"
    assert variants["v2_partial"]["partial_pct"] == 50
    assert variants["v2_partial"]["trigger_r"] == 1


def test_undefined_costs_are_not_in_settings():
    settings = load_settings()
    serialized = yaml.safe_dump(settings).lower()
    assert "commission" not in serialized
    assert "slippage" not in serialized


def test_logging_yaml_is_empty():
    logging_path = ROOT / "config" / "logging.yaml"
    assert logging_path.read_text(encoding="utf-8").strip() == ""
