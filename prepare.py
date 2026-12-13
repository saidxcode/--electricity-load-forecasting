"""Rebuild daily.csv from UCI 321. Run with python prepare.py path/to/archive.zip."""
import sys
from zipfile import ZipFile

import pandas as pd

with ZipFile(sys.argv[1]) as archive, archive.open("LD2011_2014.txt") as stream:
    x = pd.read_csv(stream, sep=";", decimal=",", index_col=0, parse_dates=True)

expected = pd.date_range("2011-01-01 00:15", "2015-01-01", freq="15min")
assert x.index.equals(expected) and x.shape[1] == 370
assert not x.isna().any().any() and x.min().min() >= 0
# Midnight ends the previous day's last interval.
x.index -= pd.Timedelta(minutes=15)
# Freeze eligibility using only the first month, before the forecast evaluation.
active = x.loc["2011-01"].sum() > 0
print("Selected meters:", active.sum())
mw = x.loc[:, active].sum(axis=1).resample("D").mean() / 1000
mw.rename("mw").to_csv("daily.csv", index_label="date", float_format="%.6f")
print(mw.groupby(mw.index.year).describe())
