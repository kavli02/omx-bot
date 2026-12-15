"""Den dagliga boten.

  python daily.py morgon   -> kör ~08:45 svensk tid. Prognos för OMXS30 idag
                              (öppning -> stängning), baserat på USA i går kväll
                              och Asien i morse.
  python daily.py kväll    -> kör ~17:20. Prognos för imorgon
                              (stängning idag -> stängning imorgon).

Varje prognos sparas i data/prognoser.csv. Nästa körning fyller i facit,
så efter några månader ser du hur boten faktiskt presterat LIVE.
"""
import sys
from datetime import date
import numpy as np
import pandas as pd
from data import download, DATA
from features import build
from markets import MARKETS
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

LOG = DATA / "prognoser.csv"


def fit_predict(X, y, x_now):
    d = pd.concat([X.fillna(0), y.rename("y")], axis=1).dropna(subset=["y"])
    m = make_pipeline(StandardScaler(), LogisticRegression(C=0.05, max_iter=2000))
    m.fit(d.drop(columns="y"), d["y"] > 0)
    p = m.predict_proba(x_now.fillna(0).to_frame().T)[0, 1]
    coefs = pd.Series(m[-1].coef_[0], index=X.columns)
    drivers = (coefs * m[0].transform(x_now.fillna(0).to_frame().T)[0]).sort_values(key=abs, ascending=False)
    return p, drivers.head(5)


def update_facit(t):
    if not LOG.exists():
        return
    log = pd.read_csv(LOG, parse_dates=["gäller_dag"])
    log["rätt"] = log["rätt"].astype(object)
    for i, row in log[log["utfall_%"].isna()].iterrows():
        d = row["gäller_dag"]
        prev = t.index[t.index < d]
        if d in t.index and len(prev):
            col = "B_ret" if row["typ"] == "morgon" else "A_ret"
            v = t.loc[prev[-1], col]
            if pd.notna(v):
                log.at[i, "utfall_%"] = round(v, 3)
                log.at[i, "rätt"] = (row["p_upp"] > 0.5) == (v > 0)
    log.to_csv(LOG, index=False)
    done = log.dropna(subset=["utfall_%"])
    if len(done):
        print(f"Live-facit hittills: {done['rätt'].astype(bool).mean():.1%} rätt på {len(done)} prognoser")


def main(mode):
    close, opn, _ = download()
    t, XA, XB = build(close, opn)
    last = t.index[-1]
    if mode == "morgon":
        # Raden 'last' i XB innehåller USA från last-dagen; Asien för nästa dag måste läsas in nu.
        # Enklast: bygg om med dagens datum som "nästa dag" när Asien har stängt.
        r = np.log(close.ffill()).diff() * 100
        x_now = XB.loc[last].copy()
        for tk, (_, _, closes) in MARKETS.items():
            if closes <= 8.5 and tk in r:
                today = r[tk].index[-1]
                x_now[tk] = r[tk].iloc[-1] if today.date() == date.today() else 0.0
        x_now["OMX_gap"] = 0.0  # okänt före öppning; uppdateras inte här
        p, drv = fit_predict(XB, t["B_ret"], x_now)
        gäller = pd.Timestamp(date.today())
    else:
        p, drv = fit_predict(XA, t["A_ret"], XA.loc[last])
        gäller = pd.bdate_range(last + pd.Timedelta(days=1), periods=1)[0]

    riktning = "UPP" if p > 0.5 else "NED"
    print(f"[{mode}] OMXS30 {gäller.date()}: {riktning}  (sannolikhet upp {p:.1%})")
    print("Viktigaste skälen:", ", ".join(f"{MARKETS.get(k, (k,))[0]} {v:+.2f}" for k, v in drv.items()))

    row = pd.DataFrame([{"körd": pd.Timestamp.now().round("min"), "typ": mode,
                         "gäller_dag": gäller.normalize(), "p_upp": round(p, 4),
                         "utfall_%": None, "rätt": None}])
    if LOG.exists():
        row = pd.concat([pd.read_csv(LOG, parse_dates=["gäller_dag"]), row])
    row.to_csv(LOG, index=False)
    update_facit(t)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "kväll")
