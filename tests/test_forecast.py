from datetime import timedelta
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

from lab.prediction import dataset, forecast
from tools.train import ROOT, STEM, read_rows


class ForecastTests(TestCase):
    def test_bundled_sources_and_forecast_dates(self):
        csv = read_rows(ROOT / 'data' / f'{STEM}.csv')
        sqlite = read_rows(ROOT / 'data' / f'{STEM}.sqlite')
        self.assertEqual(csv, sqlite)
        payload, start, end = dataset()
        self.assertEqual(len(csv), payload['source_days'])
        self.assertEqual(csv[-1][0] + timedelta(days=1), start)
        self.assertEqual(len(payload['predictions']), (end - start).days + 1)
        self.assertTrue(forecast(start - timedelta(days=1))['error'])
        self.assertFalse(forecast(end)['error'])

    def test_ingredient_conversion_and_assumed_sugar(self):
        _, start, _ = dataset()
        no_sugar = forecast(start, 0)
        sweet = forecast(start, 2)
        self.assertEqual(sweet['required']['sugar'], 8 * sum(d['count'] for d in sweet['drinks']))
        self.assertEqual(dict(no_sugar['required'], sugar=sweet['required']['sugar']), sweet['required'])
        self.assertGreater(sweet['required']['water'], 300)

    def test_static_build_is_self_contained(self):
        with TemporaryDirectory() as temp:
            output = Path(temp)
            subprocess.run([sys.executable, 'tools/build_pages.py', '--output', str(output)],
                           cwd=ROOT, capture_output=True, text=True, check=True)
            html = (output / 'index.html').read_text(encoding='utf-8')
            self.assertIn('data-mode="pages"', html)
            self.assertIn('id="forecast-data"', html)
            self.assertNotIn('hx-post', html)
            self.assertNotIn('lab/art/', html)
            for asset in ('ui.js', 'engine.js', 'style.css', 'icon.svg'):
                self.assertIn(f'"assets/lab/{asset}"', html)
                self.assertTrue((output / 'assets/lab' / asset).is_file())
            self.assertTrue((output / '.nojekyll').is_file())
