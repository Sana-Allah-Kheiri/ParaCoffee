"""Shared rules for a single simulator station; all money is integer cents."""
import json
from pathlib import Path

CATALOG = json.loads((Path(__file__).parent / 'static/lab/catalog.json').read_text(encoding='utf-8'))
RESOURCES, DRINKS = CATALOG['resources'], CATALOG['drinks']


def initial_state(revision=0):
    capacities = {key: resource['base'] for key, resource in RESOURCES.items()}
    return dict(revision=revision, wallet=CATALOG['wallet_cents'], stock=capacities.copy(),
                capacity=capacities, brewed=0, log=[])


def requirements(cups, sugar):
    return {key: (sum(cups.values()) * sugar * CATALOG['grams_per_spoon'] if key == 'sugar'
                  else sum(cups.get(drink, 0) * recipe[key] for drink, recipe in DRINKS.items()))
            for key in RESOURCES}


def CalculateLacks(required, stock):
    """Return exactly what Morty needs to buy, not a full tank refill."""
    return {key: max(0, required[key] - stock[key]) for key in RESOURCES}


def quote(state, cups, sugar):
    required = requirements(cups, sugar)
    lacks = CalculateLacks(required, state['stock'])
    steps = {key: (max(0, required[key] - state['capacity'][key]) + item['base'] - 1) // item['base']
             for key, item in RESOURCES.items()}
    return dict(required=required, lacks=lacks, steps=steps, total=sum(cups.values()),
                refill_cost=sum(lacks[key] * item['cost'] for key, item in RESOURCES.items()),
                upgrade_cost=sum(steps[key] * item['step_fee'] for key, item in RESOURCES.items()))


def FillMe(state, plan):
    """Apply an exact refill once its quote, funds, and capacity are checked."""
    state['wallet'] -= plan['refill_cost']
    for key, amount in plan['lacks'].items():
        state['stock'][key] += amount


def order_text(cups):
    return ' + '.join(f'{cups[key]} {item["name"]}' for key, item in DRINKS.items() if cups[key])


def apply_action(state, action, cups, sugar, revision):
    """Return (new_state, error_code). On error, never change the old state."""
    from copy import deepcopy

    if revision != state['revision']:
        return None, 'stale'
    if action == 'reset':
        return initial_state(revision + 1), None
    plan = quote(state, cups, sugar)
    if not plan['total']:
        return None, 'empty'
    expanded = any(plan['steps'].values())
    short = any(plan['lacks'].values())
    if action not in ('upgrade', 'brew', 'refill'):
        return None, 'invalid'
    if action == 'upgrade' and not expanded:
        return None, 'not_needed'
    if action != 'upgrade' and (expanded or (action == 'brew' and short) or (action == 'refill' and not short)):
        return None, 'review'
    cost = plan['upgrade_cost'] if action == 'upgrade' else plan['refill_cost']
    if state['wallet'] < (cost + plan['refill_cost'] if action == 'upgrade' else cost):
        return None, 'funds'
    new = deepcopy(state)
    new['revision'] += 1
    if action == 'upgrade':
        for key, item in RESOURCES.items():
            new['capacity'][key] += plan['steps'][key] * item['base']
        new['wallet'] -= cost
        detail = ', '.join(f'{RESOURCES[k]["name"]} ×{n}' for k, n in plan['steps'].items() if n)
        message = f'Morty expanded: {detail}'
    else:
        if action == 'refill':
            FillMe(new, plan)
        for key, amount in plan['required'].items():
            new['stock'][key] -= amount
        new['brewed'] += plan['total']
        message = f'{"Refilled & brewed" if action == "refill" else "Brewed"}: {order_text(cups)}'
    new['log'] = [dict(text=message, cost=cost), *new['log']][:6]
    return new, None


ERRORS = {
    'stale': 'The station changed after this quote. Review the updated order before continuing.',
    'empty': 'Choose at least one cup to check the order.',
    'invalid': 'Enter whole numbers within the limits and try again.',
    'not_needed': 'Those tanks are already large enough for the order.',
    'review': 'The station cannot complete that action as quoted. Check the order again.',
    'funds': 'Not enough CrystalCoin for this plan. Try a smaller batch or reset the station.',
}
