// Delivery-only extraction from already sealed results. No constructor, inverse,
// observer, report renderer, parser gate, selection or scientific repair.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const p = path.dirname(fileURLToPath(import.meta.url));
let jsonBytes = 0;
function read(file) {
  const raw = fs.readFileSync(path.join(p, file));
  jsonBytes += raw.length;
  return JSON.parse(raw.toString('utf8'));
}
const names = ['pilot_a', 'pilot_b', 'inactive', 'overlap', 'main_a', 'main_b'];
const catalogues = names.map(name => {
  const d = read(`generated/${name}/consumer.json`);
  const m = read(`generated/${name}/METER.json`);
  return {name, valid: d.valid, summary: d.summary, meter: m.meter, cpu: m.cpu};
});
const controls = read('generated/controls/CONTROLS.json');
const effects = {};
for (const name of ['inactive', 'overlap']) {
  const e = read(`generated/${name}/MUTANT_EFFECT.json`);
  effects[name] = {affected_base: e.affected, unaffected_base: e.unaffected.length,
    witness_count: e.witness_count, all_rows_checked: e.all_rows_checked,
    witnesses: e.witnesses_first8};
}
const x = {catalogues, controls, effects, delivery_only: true,
  scientific_code_changed: false, delivery_json_parser_bytes: jsonBytes,
  delivery_summary_rows_read: 6 * 1330};
fs.writeFileSync(path.join(p, 'COMPACT_RESULTS.json'), JSON.stringify(x, null, 2) + '\n');
process.stdout.write(JSON.stringify({delivery_json_parser_bytes: jsonBytes}) + '\n');
