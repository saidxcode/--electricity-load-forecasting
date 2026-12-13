import json
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

from api import app

client = TestClient(app)
load = pd.read_csv("daily.csv", index_col="date").mw
results = pd.read_csv("predictions.csv", index_col="date")
assert list(results.index) == list(load.index[-365:])
for day, row in results.iterrows():
    i = load.index.get_loc(day)
    request = dict(target=day, history_mw=load.iloc[i-15:i].tolist())
    response = client.post("/forecast", json=request)
    assert response.status_code == 200
    for key in ("ar", "par", "weekly"):
        assert abs(response.json()[key] - row[key]) < 1e-7
    assert abs(load[day]-row.mw) < 1e-7
    if day == "2014-01-01":
        Path("example.json").write_text(json.dumps(request, indent=2))
for invalid in ({}, dict(request, history_mw=[1]*14), dict(request, history_mw=[-1]*15),
                dict(request, target="2014-02-30"), dict(request, history_mw=[1]*16)):
    assert client.post("/forecast", json=invalid).status_code == 422
print("365 dates × 3 forecasts matched. 5 invalid payloads rejected.")
