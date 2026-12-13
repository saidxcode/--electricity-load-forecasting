from fastapi.testclient import TestClient
from api import app
import pandas as pd
client=TestClient(app)
load=pd.read_csv('load.csv').mw
for row in pd.read_csv('test.csv').itertuples():
    sample=dict(weekday=row.day%7,recent_mw=load.iloc[row.day-8:row.day].tolist()[::-1])
    assert abs(client.post('/forecast',json=sample).json()['mw']-row.par)<1e-8
assert client.post('/forecast',json={}).status_code==422
print('API checks passed')
