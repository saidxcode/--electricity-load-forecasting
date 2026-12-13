"""Shared daily load features for training and serving."""
from datetime import date, timedelta
from math import sin, cos, tau

import numpy as np

P = 15


def calendar(day):
    years = (day - date(2011, 1, 1)).days / 365.25
    return [1, years, *[int(day.weekday() == i) for i in range(1, 7)],
            sin(tau * years), cos(tau * years)]


def forecast(params, target, history):
    """history is ordered oldest first, through target minus one day."""
    def baseline(day):
        return np.dot(calendar(day), params["calendar"])

    lags = [value - baseline(target - timedelta(days=i))
            for i, value in enumerate(reversed(history), 1)]
    return {key: float(baseline(target) + np.dot(beta, lags))
            for key, beta in (("ar", params["ar"]), ("par", params["par"][target.weekday()]))}
