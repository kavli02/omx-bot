"""Hämtar och sparar dagliga kurser. Körs varje dag av daily.py."""
from pathlib import Path
import pandas as pd
import yfinance as yf
from markets import MARKETS, TARGET

DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)


def download(start="2005-01-01"):
    tickers = [TARGET] + list(MARKETS)
    raw = yf.download(tickers, start=start, auto_adjust=False,
                      progress=False, group_by="column", threads=True)
    close = raw["Close"].dropna(how="all")
    opn = raw["Open"][[TARGET]].rename(columns={TARGET: "OMX_open"})
    close.to_csv(DATA / "close.csv")
    opn.to_csv(DATA / "omx_open.csv")
    missing = [t for t in tickers if close[t].dropna().empty]
    return close, opn, missing


def load():
    close = pd.read_csv(DATA / "close.csv", index_col=0, parse_dates=True)
    opn = pd.read_csv(DATA / "omx_open.csv", index_col=0, parse_dates=True)
    return close, opn
