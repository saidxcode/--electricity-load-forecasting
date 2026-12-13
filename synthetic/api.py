import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel, Field
app=FastAPI(title='Daily load forecast')
weights=np.loadtxt('weights.csv',delimiter=',')
class Request(BaseModel):
    weekday:int=Field(ge=0,le=6)
    recent_mw:list[float]=Field(min_length=8,max_length=8)
@app.post('/forecast')
def forecast(data:Request):
    return {'mw':100+weights[data.weekday]@(np.array(data.recent_mw)-100)}
