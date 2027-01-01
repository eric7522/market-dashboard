import json
from datetime import datetime, timezone
from pathlib import Path
import yfinance as yf

DATA_PATH = Path("data.json")

SYMBOL_MAP = {
    "QQQ": "QQQ",
    "SP500": "^GSPC",
    "NDX": "^NDX",
    "SOX": "^SOX",
    "NVDA": "NVDA",
    "MSFT": "MSFT",
    "GOOGL": "GOOGL",
    "TSLA": "TSLA",
    "SPCX": "SPCX",
    "META": "META",
    "PLTR": "PLTR",
    "AVGO": "AVGO",
    "MU": "MU",
    "ANT": "ANT",
}

def main():
    existing = {}
    if DATA_PATH.exists():
        existing = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    tickers_out = existing.get("tickers", {})

    for key, yf_sym in SYMBOL_MAP.items():
        try:
            df = yf.download(yf_sym, start="1995-01-01", auto_adjust=False, progress=False)
            if df is None or df.empty:
                print(f"[SKIP] No data returned for {yf_sym}")
                continue
            close_col = df["Close"]
            if hasattr(close_col, "columns"):
                close_col = close_col.iloc[:, 0]
            pairs = []
            for idx, val in close_col.dropna().items():
                ds = idx.strftime("%Y-%m-%d")
                pairs.append([ds, round(float(val), 4)])
            if len(pairs) > 5:
                tickers_out[key] = {
                    "lastClose": pairs[-1][1],
                    "data": pairs
                }
                print(f"[OK] {key} ({yf_sym}): {len(pairs)} daily bars through {pairs[-1][0]}")
        except Exception as e:
            print(f"[WARN] Failed {key} ({yf_sym}): {e}")

    payload = {
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "note": "Daily auto-updated by GitHub Actions (yfinance full daily history)",
        "tickers": tickers_out
    }
    DATA_PATH.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    print("Saved data.json successfully.")

if __name__ == "__main__":
    main()
