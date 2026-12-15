"""Bygger förklaringsvariabler utan att fuska med tiden.

Två frågor (mål) studeras:

 A) "Köp vid stängning idag (17:30), sälj vid stängning imorgon."
    Får bara använda det som är känt kl 17:30 idag: Asien & Europa idag,
    USA/råvaror/valutor från IGÅR.

 B) "Köp vid öppning imorgon (09:00), sälj vid stängning imorgon."
    Får använda allt känt 09:00 imorgon: USA/råvaror från idag (kvällen),
    Asien som hunnit stänga imorgon bitti, samt OMX-öppningsgapet.
"""
import numpy as np
import pandas as pd
from markets import MARKETS, TARGET


def returns_on_omx_calendar(close):
    """Procentuell förändring per marknad, mätt mellan OMX handelsdagar.
    (Fyller fram priser över helgdagar så att ingen rörelse tappas bort.)"""
    omx_days = close[TARGET].dropna().index
    prices = close.ffill().reindex(omx_days)
    r = np.log(prices).diff() * 100  # log-avkastning i %
    return r


def build(close, opn):
    r = returns_on_omx_calendar(close)
    omx = close[TARGET].dropna()
    o = opn["OMX_open"].reindex(omx.index)
    # Yahoo:s OMX-öppningskurs är på vissa dagar bara gårdagens stängning -> värdelös
    bad_open = (o - omx.shift(1)).abs() < 1e-6
    o = o.mask(bad_open)

    t = pd.DataFrame(index=omx.index)
    # ---- mål ----
    t["A_ret"] = r[TARGET].shift(-1)                              # close t -> close t+1
    t["B_ret"] = (np.log(omx / o) * 100).shift(-1)                # open t+1 -> close t+1
    t["gap_next"] = (np.log(o / omx.shift(1)) * 100).shift(-1)    # öppningsgap t+1

    XA, XB = pd.DataFrame(index=t.index), pd.DataFrame(index=t.index)
    for tk, (name, grp, closes) in MARKETS.items():
        if tk not in r or r[tk].dropna().empty:
            continue
        # A: känt 17:30 dag t?
        XA[tk] = r[tk] if closes <= 17.5 else r[tk].shift(1)
        # B: känt 09:00 dag t+1?
        XB[tk] = r[tk].shift(-1) if closes <= 8.5 else (r[tk] if closes <= 24 else np.nan)
    # OMX egen historik (momentum / mean reversion)
    XA["OMX_idag"] = r[TARGET]
    XA["OMX_5d"] = r[TARGET].rolling(5).sum()
    XB["OMX_idag"] = r[TARGET]
    XB["OMX_gap"] = t["gap_next"]
    return t, XA, XB
