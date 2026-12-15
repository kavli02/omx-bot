"""Letar samband och testar dem ärligt.

1. Korrelation mellan varje marknad och OMXS30 nästa dag (+ hur ofta riktningen stämmer).
2. Walk-forward-test: modellen tränas bara på det förflutna och gissar sedan
   upp/ned år för år. Jämförs med den enkla regeln "gissa alltid upp".
"""
import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from markets import MARKETS
from data import load
from features import build

COST = 0.05  # % per affär (courtage + spread), ungefärligt för t.ex. en indexterminer/ETF


def name(tk):
    return MARKETS[tk][0] if tk in MARKETS else tk


def single_factor(X, y, label):
    rows = []
    d = pd.concat([X, y.rename("y")], axis=1).dropna(subset=["y"])
    for c in X.columns:
        s = d[[c, "y"]].dropna()
        s = s[s[c] != 0]
        if len(s) < 500:
            continue
        rho = s[c].corr(s["y"])
        tstat = rho * np.sqrt(len(s) - 2) / np.sqrt(1 - rho**2)
        hit = (np.sign(s[c]) == np.sign(s["y"])).mean()
        rows.append((name(c), len(s), rho, tstat, hit))
    df = pd.DataFrame(rows, columns=["marknad", "dagar", "korrelation", "t-värde", "samma_riktning"])
    df = df.reindex(df["korrelation"].abs().sort_values(ascending=False).index)
    print(f"\n=== {label}: enskilda samband (sorterat efter styrka) ===")
    print(f"(t-värde över ~3.5 behövs innan något är troligt verkligt när {len(df)} saker testas)")
    print(df.head(15).to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    return df


def walk_forward(X, y, label, first_test_year=2012):
    d = pd.concat([X.fillna(0), y.rename("y")], axis=1).dropna(subset=["y"])
    d = d[d.index.year >= 2006]
    model = make_pipeline(StandardScaler(), LogisticRegression(C=0.05, max_iter=2000))
    out = []
    for yr in range(first_test_year, d.index.year.max() + 1):
        tr, te = d[d.index.year < yr], d[d.index.year == yr]
        if te.empty:
            continue
        model.fit(tr.drop(columns="y"), tr["y"] > 0)
        p = model.predict_proba(te.drop(columns="y"))[:, 1]
        out.append(pd.DataFrame({"p": p, "y": te["y"]}, index=te.index))
    res = pd.concat(out)
    res["gissning_upp"] = res["p"] > 0.5
    res["rätt"] = res["gissning_upp"] == (res["y"] > 0)
    pos = np.where(res["gissning_upp"], 1, -1)
    trades = np.r_[1, np.abs(np.diff(pos)) > 0]
    res["strategi"] = pos * res["y"] - trades * COST

    base = (res["y"] > 0).mean()
    print(f"\n=== {label}: walk-forward {res.index[0].date()} – {res.index[-1].date()} ({len(res)} dagar) ===")
    print(f"Modellen gissar rätt riktning:     {res['rätt'].mean():.1%}")
    print(f"'Gissa alltid upp' gissar rätt:    {base:.1%}")
    conf = res[(res.p - 0.5).abs() > 0.05]
    if len(conf):
        print(f"När modellen är säker (p>55%/<45%): {conf['rätt'].mean():.1%} på {len(conf)} dagar")
    print(f"Strategi (lång/kort, efter {COST}% kostnad): {res['strategi'].sum():+.0f}% ackumulerat")
    print(f"Bara äga OMXS30 samma dagar:        {res['y'].sum():+.0f}%")
    yearly = res.groupby(res.index.year).agg(träff=("rätt", "mean"), strategi=("strategi", "sum"), omx=("y", "sum"))
    print(yearly.to_string(float_format=lambda v: f"{v:.2f}"))
    return res, model


if __name__ == "__main__":
    close, opn = load()
    t, XA, XB = build(close, opn)
    single_factor(XA, t["A_ret"], "A: stängning -> stängning nästa dag")
    walk_forward(XA, t["A_ret"], "A: stängning -> stängning")
    single_factor(XB, t["B_ret"], "B: öppning -> stängning nästa dag")
    walk_forward(XB, t["B_ret"], "B: öppning -> stängning")
    single_factor(XB.drop(columns=["OMX_gap"]), t["gap_next"], "Bonus: vad förklarar OMX öppningsgap?")
