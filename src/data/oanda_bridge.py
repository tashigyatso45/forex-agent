"""
OANDA v20 REST API bridge. Replaces the MT5 bridge for cross-platform support.
Same public interface: fetch_candles, account_state, open_positions, place_order, modify_order, close_order.
Downstream code (agents, safety, sizing) does not need to know the broker.
"""
import os
import httpx
import pandas as pd
from datetime import datetime, timezone
from typing import Literal


BASE_URL_PRACTICE = "https://api-fxpractice.oanda.com"
BASE_URL_LIVE = "https://api-fxtrade.oanda.com"

TF_MAP = {
    "M15": "M15",
    "H1": "H1",
    "H4": "H4",
    "D1": "D",
}


def _base_url() -> str:
    return BASE_URL_LIVE if os.getenv("OANDA_ENV", "practice") == "live" else BASE_URL_PRACTICE


def _headers() -> dict:
    token = os.getenv("OANDA_API_TOKEN")
    if not token:
        raise RuntimeError("OANDA_API_TOKEN not set")
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def _account_id() -> str:
    acc = os.getenv("OANDA_ACCOUNT_ID")
    if not acc:
        raise RuntimeError("OANDA_ACCOUNT_ID not set")
    return acc


def _instrument(pair: str) -> str:
    """Convert EURUSD -> EUR_USD (OANDA format)."""
    if len(pair) == 6:
        return f"{pair[:3]}_{pair[3:]}"
    return pair


def health_check() -> tuple[bool, str]:
    try:
        with httpx.Client(timeout=10) as c:
            r = c.get(f"{_base_url()}/v3/accounts/{_account_id()}/summary", headers=_headers())
            r.raise_for_status()
            data = r.json()["account"]
            return True, f"connected · {data['alias']} · {data['currency']} · balance {data['balance']}"
    except Exception as e:
        return False, f"failed: {e}"


def fetch_candles(pair: str, timeframe: str, count: int = 200) -> pd.DataFrame:
    """Fetch OHLCV as a DataFrame indexed by UTC timestamp."""
    granularity = TF_MAP.get(timeframe, timeframe)
    params = {"granularity": granularity, "count": count, "price": "M"}
    with httpx.Client(timeout=15) as c:
        r = c.get(
            f"{_base_url()}/v3/instruments/{_instrument(pair)}/candles",
            headers=_headers(),
            params=params,
        )
        r.raise_for_status()
        candles = r.json()["candles"]

    rows = []
    for cd in candles:
        if not cd.get("complete", True):
            continue
        mid = cd["mid"]
        rows.append({
            "ts": pd.to_datetime(cd["time"], utc=True),
            "open": float(mid["o"]),
            "high": float(mid["h"]),
            "low": float(mid["l"]),
            "close": float(mid["c"]),
            "volume": int(cd.get("volume", 0)),
        })
    df = pd.DataFrame(rows).set_index("ts")
    return df


def account_state() -> dict:
    with httpx.Client(timeout=10) as c:
        r = c.get(f"{_base_url()}/v3/accounts/{_account_id()}/summary", headers=_headers())
        r.raise_for_status()
        a = r.json()["account"]
        return {
            "balance": float(a["balance"]),
            "equity": float(a["NAV"]),
            "currency": a["currency"],
            "margin_used": float(a["marginUsed"]),
            "margin_available": float(a["marginAvailable"]),
            "open_position_count": int(a["openPositionCount"]),
            "unrealized_pl": float(a["unrealizedPL"]),
        }


def open_positions() -> list[dict]:
    with httpx.Client(timeout=10) as c:
        r = c.get(f"{_base_url()}/v3/accounts/{_account_id()}/openPositions", headers=_headers())
        r.raise_for_status()
        positions = []
        for p in r.json()["positions"]:
            long_units = int(p["long"]["units"])
            short_units = int(p["short"]["units"])
            if long_units != 0:
                positions.append({
                    "pair": p["instrument"].replace("_", ""),
                    "direction": "buy",
                    "units": long_units,
                    "avg_price": float(p["long"]["averagePrice"]),
                    "unrealized_pl": float(p["long"]["unrealizedPL"]),
                })
            if short_units != 0:
                positions.append({
                    "pair": p["instrument"].replace("_", ""),
                    "direction": "sell",
                    "units": abs(short_units),
                    "avg_price": float(p["short"]["averagePrice"]),
                    "unrealized_pl": float(p["short"]["unrealizedPL"]),
                })
        return positions


def place_order(
    pair: str,
    direction: Literal["buy", "sell"],
    units: int,
    stop_loss: float,
    take_profit: float,
) -> dict:
    """Place a market order with mandatory SL and TP. Returns order response."""
    if stop_loss is None or take_profit is None:
        raise ValueError("Stop loss and take profit are mandatory on every order")

    signed_units = units if direction == "buy" else -units
    body = {
        "order": {
            "type": "MARKET",
            "instrument": _instrument(pair),
            "units": str(signed_units),
            "timeInForce": "FOK",
            "positionFill": "DEFAULT",
            "stopLossOnFill": {"price": f"{stop_loss:.5f}"},
            "takeProfitOnFill": {"price": f"{take_profit:.5f}"},
        }
    }
    with httpx.Client(timeout=15) as c:
        r = c.post(
            f"{_base_url()}/v3/accounts/{_account_id()}/orders",
            headers=_headers(),
            json=body,
        )
        r.raise_for_status()
        return r.json()


def close_position(pair: str, direction: Literal["buy", "sell"]) -> dict:
    body = {"longUnits": "ALL"} if direction == "buy" else {"shortUnits": "ALL"}
    with httpx.Client(timeout=15) as c:
        r = c.put(
            f"{_base_url()}/v3/accounts/{_account_id()}/positions/{_instrument(pair)}/close",
            headers=_headers(),
            json=body,
        )
        r.raise_for_status()
        return r.json()


def modify_stop_loss(trade_id: str, new_sl: float) -> dict:
    body = {"stopLoss": {"price": f"{new_sl:.5f}"}}
    with httpx.Client(timeout=10) as c:
        r = c.put(
            f"{_base_url()}/v3/accounts/{_account_id()}/trades/{trade_id}/orders",
            headers=_headers(),
            json=body,
        )
        r.raise_for_status()
        return r.json()
