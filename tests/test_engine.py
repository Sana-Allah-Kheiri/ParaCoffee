import json
from pathlib import Path
import shutil
import subprocess
from unittest import TestCase, skipUnless

from lab.engine import CATALOG, DRINKS, CalculateLacks, FillMe, apply_action, initial_state, quote

ROOT = Path(__file__).resolve().parents[1]


def cups(**selection):
    return dict(dict.fromkeys(DRINKS, 0), **selection)


class RulesTests(TestCase):
    def test_exact_shortfall_and_free_sugar(self):
        start = initial_state()
        self.assertEqual(start['wallet'], 100_000)
        first, error = apply_action(start, 'brew', cups(latte=1), 3, 0)
        self.assertIsNone(error)
        self.assertEqual(first['stock'], dict(water=100, milk=50, coffee=76, sugar=68))
        plan = quote(first, cups(latte=1), 3)
        self.assertEqual(CalculateLacks(plan['required'], first['stock']), dict(water=100, milk=100, coffee=0, sugar=0))
        self.assertEqual(plan['refill_cost'], 500)
        refilled = dict(first, stock=first['stock'].copy())
        FillMe(refilled, plan)
        self.assertEqual(refilled['stock'], dict(water=200, milk=150, coffee=76, sugar=68))
        second, error = apply_action(first, 'refill', cups(latte=1), 3, 1)
        self.assertIsNone(error)
        self.assertEqual(second['stock'], dict(water=0, milk=0, coffee=52, sugar=56))
        self.assertEqual(second['wallet'], 99_500)
        first['stock']['sugar'] = 0
        sugar_plan = quote(first, cups(espresso=1), 2)
        self.assertEqual(sugar_plan['lacks']['sugar'], 8)
        self.assertEqual(sugar_plan['refill_cost'], 0)
        third, error = apply_action(first, 'refill', cups(espresso=1), 2, 1)
        self.assertIsNone(error)
        self.assertEqual(third['wallet'], 100_000)

    def test_upgrades_only_add_capacity(self):
        start = initial_state()
        order = cups(cappuccino=2)
        plan = quote(start, order, 0)
        self.assertEqual(plan['steps'], dict(water=1, milk=0, coffee=0, sugar=0))
        self.assertEqual(apply_action(start, 'refill', order, 0, 0), (None, 'review'))
        poor = dict(start, wallet=plan['upgrade_cost'] + plan['refill_cost'] - 1)
        self.assertEqual(apply_action(poor, 'upgrade', order, 0, 0), (None, 'funds'))
        upgraded, error = apply_action(start, 'upgrade', order, 0, 0)
        self.assertIsNone(error)
        self.assertEqual(upgraded['capacity'], dict(water=600, milk=200, coffee=100, sugar=80))
        self.assertEqual(upgraded['stock'], start['stock'])
        self.assertEqual(upgraded['wallet'], 98_800)
        self.assertEqual(apply_action(upgraded, 'upgrade', order, 0, 0), (None, 'stale'))
        final, error = apply_action(upgraded, 'refill', order, 0, 1)
        self.assertIsNone(error)
        self.assertEqual(final['wallet'], 98_600)
        self.assertEqual(start, initial_state())
        self.assertEqual(apply_action(final, 'reset', {}, 0, 2), (initial_state(3), None))

    @skipUnless(shutil.which('node'), 'Node.js is needed for browser-engine parity')
    def test_browser_python_parity(self):
        commands = [
            ('brew', cups(), 0, 0),
            ('brew', cups(latte=1), 3, 0),
            ('refill', cups(latte=1), 3, 1),
            ('upgrade', cups(espresso=5, latte=3, cappuccino=2), 2, 1),
            ('upgrade', cups(espresso=5, latte=3, cappuccino=2), 2, 2),
            ('refill', cups(espresso=5, latte=3, cappuccino=2), 2, 3),
            ('upgrade', cups(espresso=20, latte=20, cappuccino=20), 3, 4),
            ('reset', cups(), 0, 4),
            *[('refill' if i >= 5 else 'brew', cups(espresso=1), 0, 5 + i) for i in range(10)],
        ]
        expected = []
        state = initial_state()
        for action, order, sugar, revision in commands:
            plan = quote(state, order, sugar)
            next_state, error = apply_action(state, action, order, sugar, revision)
            expected.append(dict(plan=plan, next=next_state, error=error))
            state = next_state or state
        process = subprocess.run(['node', 'tests/parity.cjs'], cwd=ROOT, capture_output=True, text=True,
                                 input=json.dumps(dict(catalog=CATALOG, commands=commands)), check=True)
        self.assertEqual(json.loads(process.stdout), expected)
