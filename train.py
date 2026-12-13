"""Fit once on 2011–13 and score one-day forecasts throughout 2014."""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from model import P, calendar

rng = np.random.default_rng(73)
df = pd.read_csv("daily.csv", parse_dates=["date"]).set_index("date")
assert df.index.equals(pd.date_range("2011-01-01", "2014-12-31"))
assert np.isfinite(df.mw).all() and (df.mw > 0).all()
cut = df.index.get_loc("2014-01-01")
D = np.array([calendar(t.date()) for t in df.index])
y = df.mw.to_numpy()
base = np.linalg.lstsq(D[:cut], y[:cut], rcond=None)[0]
x = y - D @ base
X = np.column_stack([x[P-j:len(x)-j] for j in range(1, P+1)])
train = np.arange(P, cut) - P
weekdays = df.index.weekday.to_numpy()[P:]


def estimator(rows):
    A, b = X[rows], x[P:][rows]

    @lru_cache(None)
    def fit(bits):
        cols = np.flatnonzero(bits)
        beta = np.zeros(P)
        beta[cols] = np.linalg.lstsq(A[:, cols], b, rcond=None)[0]
        bic = len(b)*np.log(np.mean((b-A @ beta)**2)) + len(cols)*np.log(len(b))
        return bic, beta.tolist()
    return fit


def genetic(rows):
    fit = estimator(rows)
    pop = rng.integers(2, size=(48, P))
    for _ in range(40):
        elite = np.array(sorted(pop, key=lambda v: fit(tuple(v))[0])[:12])
        a, b = elite[rng.integers(12, size=(2, 36))]
        children = np.where(rng.random(a.shape) < .5, a, b)
        pop = np.vstack([elite, children ^ (rng.random(a.shape) < 1/P)])
    return min((fit(tuple(v)) for v in pop), key=lambda item: item[0])


fit_ar = estimator(train)
bic, ar = min(fit_ar(tuple(np.arange(P) < k)) for k in range(1, P+1))
periodic = [genetic(train[weekdays[train] == i]) for i in range(7)]
par = np.array([b for _, b in periodic])
params = dict(calendar=base.tolist(), ar=ar, par=par.tolist())
Path("model.json").write_text(json.dumps(params, indent=2))
test = df.iloc[cut:].copy()
A = X[cut-P:]
baseline = D[cut:] @ base
test["weekly"] = y[cut-7:-7]
test["ar"] = baseline + A @ ar
test["par"] = baseline + (A * par[test.index.weekday]).sum(axis=1)
test.to_csv("predictions.csv", float_format="%.8f")
print("AR order", np.count_nonzero(ar))
print("Training BIC (conditional, excluding shared calendar and scale terms)", bic, sum(v for v,_ in periodic))
print("Test MAE (MW)")
print(test.drop(columns="mw").sub(test.mw, axis=0).abs().mean())
