import yfinance as yf

SYMBOLS = {"GC=F": "gold", "SI=F": "silver"}


def fetch_prices(start, end):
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


if __name__ == "__main__":
    prices = fetch_prices("2026-12-01", "2026-12-28")
    print(len(prices), "rows")
    print(prices[0])
    print(prices[-1])
