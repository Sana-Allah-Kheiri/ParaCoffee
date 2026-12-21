#!/usr/bin/env python3
"""Train on daily sales and export a compact, identical forecast for both UIs."""
import argparse
import csv
from contextlib import closing
from datetime import date, timedelta
import json
from math import cos, pi, sin
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.engine import DRINKS  # noqa: E402

KEYS = ('date', *(f'{key}_cups_sold' for key in DRINKS))
STEM = 'hypothetical_coffee_shop_sales_365_days'
OUT = ROOT / 'lab/static/lab/forecast.json'


def read_rows(path):
    if path.suffix.lower() in ('.sqlite', '.sqlite3', '.db'):
        with closing(sqlite3.connect(f'{path.resolve().as_uri()}?mode=ro', uri=True)) as db:
            raw = db.execute(f'SELECT {", ".join(KEYS)} FROM daily_coffee_sales').fetchall()
    else:
        with path.open(newline='', encoding='utf-8-sig') as stream:
            reader = csv.DictReader(stream)
            if not set(KEYS).issubset(reader.fieldnames or []):
                raise ValueError(f'Dataset must have columns: {", ".join(KEYS)}')
            raw = [tuple(row[key] for key in KEYS) for row in reader]
    rows = sorted((date.fromisoformat(day), tuple(int(n) for n in counts)) for day, *counts in raw)
    if len(rows) < 60 or any(n < 0 for _, counts in rows for n in counts):
        raise ValueError('Expected at least 60 days and nonnegative integer cup counts.')
    if any((b[0] - a[0]).days != 1 for a, b in zip(rows, rows[1:])):
        raise ValueError('Dates must be unique and consecutive; missing days are not silently treated as zero.')
    return rows


def feature(day):
    ordinal = day.timetuple().tm_yday - 1
    year_days = (date(day.year + 1, 1, 1) - date(day.year, 1, 1)).days
    angle = 2 * pi * ordinal / year_days
    return [*(int(day.weekday() == i) for i in range(7)), int(day.weekday() >= 5), sin(angle), cos(angle)]


def train(rows, horizon):
    import numpy as np
    from sklearn.ensemble import RandomForestRegressor

    days, counts = zip(*rows)
    x = [feature(day) for day in days]
    y = np.array(counts)
    split = int(len(days) * .8)
    model = RandomForestRegressor(n_estimators=240, min_samples_leaf=5, random_state=42, n_jobs=1)
    model.fit(x[:split], y[:split])
    actual = y[split:]
    estimate = model.predict(x[split:])
    means = np.array([y[[i for i, day in enumerate(days[:split]) if day.weekday() == weekday]].mean(axis=0)
                      for weekday in range(7)])
    baseline = np.array([means[day.weekday()] for day in days[split:]])
    metrics = {key: {'forest': round(float(np.abs(actual[:, i] - estimate[:, i]).mean()), 2),
                     'baseline': round(float(np.abs(actual[:, i] - baseline[:, i]).mean()), 2)}
               for i, key in enumerate(DRINKS)}
    model.fit(x, y)
    start = days[-1] + timedelta(days=1)
    future = [start + timedelta(days=i) for i in range(horizon)]
    predictions = model.predict([feature(day) for day in future])
    return dict(start=start.isoformat(), end=future[-1].isoformat(), source_days=len(days),
                training_start=days[0].isoformat(), training_end=days[-1].isoformat(),
                holdout_start=days[split].isoformat(), holdout_days=len(days) - split,
                metrics=metrics, drinks=list(DRINKS),
                predictions=[[max(0, int(n + .5)) for n in row] for row in predictions])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'data' / f'{STEM}.csv')
    parser.add_argument('--verify-inputs', action='store_true', help='Verify the bundled CSV and SQLite agree.')
    parser.add_argument('--horizon', type=int, default=730)
    parser.add_argument('--output', type=Path, default=OUT)
    args = parser.parse_args()
    if not 1 <= args.horizon <= 3660:
        parser.error('horizon must be between 1 and 3660 days')
    if args.verify_inputs:
        if read_rows(ROOT / 'data' / f'{STEM}.csv') != read_rows(ROOT / 'data' / f'{STEM}.sqlite'):
            parser.error('Bundled CSV and SQLite disagree.')
        print('Bundled CSV and SQLite agree.')
    artifact = train(read_rows(args.source), args.horizon)
    args.output.write_text(json.dumps(artifact, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f"Holdout: {artifact['holdout_days']} days from {artifact['holdout_start']}; MAE (cups/day): {artifact['metrics']}")
    print(f"Wrote {len(artifact['predictions'])} daily forecasts: {artifact['start']} to {artifact['end']} → {args.output}")


if __name__ == '__main__':
    main()
