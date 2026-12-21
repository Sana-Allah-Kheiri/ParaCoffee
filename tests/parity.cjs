const fs = require('node:fs');
const createEngine = require('../lab/static/lab/engine.js');
const { catalog, commands } = JSON.parse(fs.readFileSync(0, 'utf8'));
const engine = createEngine(catalog);
let state = engine.initialState();
const output = commands.map(([action, cups, sugar, revision]) => {
  const plan = engine.quote(state, cups, sugar);
  const [next, error] = engine.applyAction(state, action, cups, sugar, revision);
  state = next || state;
  return {plan, next, error};
});
process.stdout.write(JSON.stringify(output));
