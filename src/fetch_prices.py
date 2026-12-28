"""Pull daily gold and silver closing prices from Yahoo Finance."""

import yfinance as yf

# Yahoo's symbols for gold and silver futures.
SYMBOLS = {"GC=F": "gold", "SI=F": "silver"}


def fetch_prices(start, end):
    """Return one row per metal per trading day. The end date is not included."""
    rows = []
    for symbol, metal in SYMBOLS.items():
        history = yf.Ticker(symbol).history(start=start, end=end)
        if history.empty:
            raise ValueError(f"No prices came back for {symbol}")
        for day, row in history.iterrows():
            rows.append({
                "price_date": day.date().isoformat(),
                "metal": metal,
                "close_usd": round(float(row["Close"]), 4),
            })
    return rows
