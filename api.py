"""Run locally with python -m uvicorn api:app."""
import json
from datetime import date
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field, confloat

from model import P, forecast

params = json.loads(Path(__file__).with_name("model.json").read_text())
app = FastAPI(title="Portugal | Daily load", version="1.0")


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")
    target: date = Field(description="Day to forecast, Portuguese local calendar")
    history_mw: list[confloat(ge=0, le=1000000, allow_inf_nan=False, strict=True)] = Field(
        min_length=P, max_length=P,
        description="15 consecutive daily means in MW, oldest first, ending yesterday")


@app.post("/forecast")
def predict(body: Request):
    """Historical cohort only. No live data retrieval or automatic retraining."""
    values = forecast(params, body.target, body.history_mw)
    return dict(target=body.target, unit="MW", **values, weekly=body.history_mw[-7])
