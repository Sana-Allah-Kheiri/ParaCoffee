/* Browser implementation of lab/engine.py; catalog and parity tests are shared. */
(function (root) {
  'use strict';
  function createEngine(catalog) {
    const resources = Object.entries(catalog.resources);
    const drinks = Object.entries(catalog.drinks);
    const mapResources = fn => Object.fromEntries(resources.map(([key, resource]) => [key, fn(key, resource)]));
    const totalCups = cups => drinks.reduce((sum, [key]) => sum + (cups[key] || 0), 0);
    function initialState(revision = 0) {
      const capacity = mapResources((_, item) => item.base);
      return {revision, wallet: catalog.wallet_cents, stock: {...capacity}, capacity, brewed: 0, log: []};
    }
    function requirements(cups, sugar) {
      return mapResources(key => key === 'sugar' ? totalCups(cups) * sugar * catalog.grams_per_spoon :
        drinks.reduce((sum, [drink, recipe]) => sum + (cups[drink] || 0) * recipe[key], 0));
    }
    function CalculateLacks(required, stock) {
      return mapResources(key => Math.max(0, required[key] - stock[key]));
    }
    function quote(state, cups, sugar) {
      const required = requirements(cups, sugar);
      const lacks = CalculateLacks(required, state.stock);
      const steps = mapResources((key, item) => Math.ceil(Math.max(0, required[key] - state.capacity[key]) / item.base));
      return {required, lacks, steps, total: totalCups(cups),
        refill_cost: resources.reduce((sum, [key, item]) => sum + lacks[key] * item.cost, 0),
        upgrade_cost: resources.reduce((sum, [key, item]) => sum + steps[key] * item.step_fee, 0)};
    }
    function FillMe(state, plan) {
      state.wallet -= plan.refill_cost;
      for (const [key] of resources) state.stock[key] += plan.lacks[key];
    }
    function applyAction(state, action, cups, sugar, revision) {
      if (revision !== state.revision) return [null, 'stale'];
      if (action === 'reset') return [initialState(revision + 1), null];
      const plan = quote(state, cups, sugar);
      if (!plan.total) return [null, 'empty'];
      const expanded = Object.values(plan.steps).some(Boolean);
      const short = Object.values(plan.lacks).some(Boolean);
      if (!['upgrade', 'brew', 'refill'].includes(action)) return [null, 'invalid'];
      if (action === 'upgrade' && !expanded) return [null, 'not_needed'];
      if (action !== 'upgrade' && (expanded || (action === 'brew' && short) || (action === 'refill' && !short))) return [null, 'review'];
      const cost = action === 'upgrade' ? plan.upgrade_cost : plan.refill_cost;
      if (state.wallet < cost + (action === 'upgrade' ? plan.refill_cost : 0)) return [null, 'funds'];
      const result = {...state, stock: {...state.stock}, capacity: {...state.capacity}, revision: revision + 1};
      let text;
      if (action === 'upgrade') {
        for (const [key, item] of resources) result.capacity[key] += plan.steps[key] * item.base;
        result.wallet -= cost;
        text = 'Morty expanded: ' + resources.filter(([key]) => plan.steps[key]).map(([key, item]) => `${item.name} ×${plan.steps[key]}`).join(', ');
      } else {
        if (action === 'refill') FillMe(result, plan);
        for (const [key] of resources) result.stock[key] -= plan.required[key];
        result.brewed += plan.total;
        text = (action === 'refill' ? 'Refilled & brewed: ' : 'Brewed: ') + drinks.filter(([key]) => cups[key]).map(([key, item]) => `${cups[key]} ${item.name}`).join(' + ');
      }
      result.log = [{text, cost}, ...state.log].slice(0, 6);
      return [result, null];
    }
    return {initialState, requirements, CalculateLacks, quote, FillMe, applyAction};
  }
  if (typeof module !== 'undefined') module.exports = createEngine;
  else root.ParaCoffeeEngine = createEngine;
})(globalThis);
