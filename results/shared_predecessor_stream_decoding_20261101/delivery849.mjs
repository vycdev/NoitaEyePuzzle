// Administrative extraction from ALREADY SEALED compact receipts, not a new test.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const d=path.dirname(new URL(import.meta.url).pathname);
const root=path.resolve(d,'../..');
let inputBytes=0;
function read(name) { const b=fs.readFileSync(path.join(d,name)); inputBytes+=b.length; return JSON.parse(b); }
const validation=read('FINAL_VALIDATION.json');
const controls=read('CONTROLS.json');
const manifest=read('GENERATED_MANIFEST.json');
const pins=read('FROZEN_PINS.json');
const failures=[];
let pinBytes=0;
for (const [file,hash] of Object.entries(pins.sha256)) {
  const b=fs.readFileSync(path.join(root,file));pinBytes+=b.length;
  if (crypto.createHash('sha256').update(b).digest('hex')!==hash) failures.push(file);
}
const parserOnly=controls.routes.filter(r=>r.result.decision===null);
const parserOnlyBytes=parserOnly.reduce((n,r)=>n+manifest.files['generated/controls/'+r.name+'/REPORT.md'].bytes,0);
const launches=['PROBE','CONTROLS','PILOT_A','PILOT_B','MINIMUM','SHIFT','MAIN_A','MAIN_B'].map(n=>read(n+'_LAUNCH.json'));
const pairComparisons=[read('PILOT_COMPARISON.json'),read('MAIN_COMPARISON.json')];
const summary={administrative_only:true,ok:validation.ok&&failures.length===0,
  pins_checked:Object.keys(pins.sha256).length,pin_failures:failures,
  owned_children:launches.length,all_collected:launches.every(r=>r.collected),
  measured_child_cpu:launches.reduce((n,r)=>n+r.child_cpu,0),
  measured_stage_parent_cpu:launches.reduce((n,r)=>n+r.parent_cpu,0),
  inclusive_cpu_rounded_up:Math.ceil(validation.inclusive.cpu),
  controls:controls.routes.length,semantic_C_controls:controls.routes.length-parserOnly.length,
  parser_only_controls:parserOnly.map(r=>r.name),parser_only_bytes:parserOnlyBytes,
  complete_C_input_bytes:validation.meters.parser_bytes-parserOnlyBytes,
  comparison_bytes_read:pairComparisons.reduce((n,r)=>n+r.bytes_read,0),
  generated_files:Object.keys(manifest.files).length,generated_bytes:manifest.total_bytes,
  receipt_bytes_read:inputBytes,pin_bytes_read:pinBytes,
  repeated_construction_credit:false,independent_human_or_blinding_credit:false,
  no_new_scientific_validation:true};
fs.writeFileSync(path.join(d,'DELIVERY_SUMMARY.json'),JSON.stringify(summary,null,2)+'\n');
console.log(JSON.stringify(summary,null,2));
if (!summary.ok) process.exitCode=2;
