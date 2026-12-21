import json
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from .engine import DRINKS, requirements


@lru_cache(maxsize=1)
def dataset():
    payload = json.loads((Path(__file__).parent / 'static/lab/forecast.json').read_text(encoding='utf-8'))
    return payload, date.fromisoformat(payload['start']), date.fromisoformat(payload['end'])


def forecast(day=None, sugar=1):
    payload, start, end = dataset()
    tomorrow = date.today() + timedelta(days=1)
    day = day or (tomorrow if start <= tomorrow <= end else start)
    index = (day - start).days
    cups = dict(zip(payload['drinks'], payload['predictions'][index])) if start <= day <= end else None
    return dict(day=day.isoformat(), start=start.isoformat(), end=end.isoformat(), sugar=sugar,
                error='' if cups is not None else 'Choose a date within the forecast window.',
                drinks=[dict(key=k, name=v['name'], count=cups[k], **payload['metrics'][k])
                        for k, v in DRINKS.items()] if cups is not None else [],
                required=requirements(cups, sugar) if cups is not None else None,
                metadata=payload)
