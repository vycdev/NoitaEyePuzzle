#!/usr/bin/env python3
"""Rebuild the published stop report from sealed local receipts; no new plants."""
import datetime,json,statistics,sys
from pathlib import Path
import run as r

def read(name):return json.loads((r.H/name).read_text())
def compact_rows(records):
 out=[]
 for n,A,mode in sorted({(x['n'],x.get('A',3),x['mode']) for x in records}):
  rows=[x for x in records if (x['n'],x.get('A',3),x['mode'])==(n,A,mode)];by=[{q['level']:q for q in x['rows']} for x in rows];last='E_iso_'+str(len(r.atomic(r.shape(n)['iso'])))
  out.append({'n':n,'A':A,'reader':mode,'plants':len(rows),'C0_counts':[d['C0']['classes'] for d in by],'C0_bits':[d['C0']['bits'] for d in by],'last_true_counts':[d[last]['classes'] for d in by],'mean_bits_per_equality':statistics.mean(d[last]['bits_per_equality'] for d in by),'mean_shared_opening_gain':statistics.mean(d['E_open']['gain_bits'] for d in by),'censor_rate':sum(not d['C0']['exact'] for d in by)/len(by)})
 return out

def assemble():
 s0=read('STAGE0.json');v=read('SAMPLER_VALIDATION.json');re=read('REHEARSAL.json');p=read('PILOT.json');b=read('BUDGET_OPTIONS.json')
 assert s0['pass'] and v['pass'] and re['pass'] and re['fibres']==12 and re['set_comparisons']==132
 # Authenticate and rebuild every selected physical/SAT route used in the conclusion.
 for record in re['rows']+p['rows']:assert r.reload(record['stem'])==record['rows']
 seal=read('PILOT_SEAL.json')
 for stem,pin in seal['outputs'].items():assert r.digest(r.G/(stem+'_sets.json'))==pin
 assert p['verdict']=='PILOT_STOP' and not p['pass'] and p['forecast_s_at_2x']>p['available_s']
 assert not (r.H/'MAIN.json').exists() and not (r.H/'MAIN_FREEZE.json').exists()
 rehearsal=compact_rows(re['rows']);pilot=compact_rows([dict(x,n=6,A=3) for x in p['rows']])
 table=['|Stage|N/A|Reader|Plants|C0 classes|Final true classes|Mean bits/equality|Shared-opening gain|Censor rate|','|---|---|---|---:|---|---|---:|---:|---:|']
 for stage,rows in [('Development rehearsal',rehearsal),('Excluded power pilot',pilot)]:
  for x in rows:table.append(f"|{stage}|{x['n']}/{x['A']}|{x['reader']}|{x['plants']}|{x['C0_counts']}|{x['last_true_counts']}|{x['mean_bits_per_equality']:.9f}|{x['mean_shared_opening_gain']:.1f}|{x['censor_rate']:.1%}|")
 summary='\n'.join(table)
 interpretation=f'''The power criterion passed: expected eight-plant bootstrap half-widths are {p['calibration'][0]['half_width']:.9f} (K0) and {p['calibration'][1]['half_width']:.9f} (LF4) bits per equality, below .25. These estimates use only two pilot plants per reader and are unstable population-precision estimates. The exposed hand fixture independently detects the exact 16→4 class drop (2 bits), so zero gains in other controls do not indicate an insensitive counter.

The unchanged operation proxy and conservative four-times pilot fibre-cost allowance, followed by the required two-times safety factor, forecast **{p['forecast_s_at_2x']:.3f} seconds ({p['forecast_s_at_2x']/3600:.3f} hours)** for the 96-plant main. The decision had {p['available_s']:.3f} seconds available after the predeclared 900-second delivery reserve: a {b['shortfall_s']:.3f}-second shortfall. Raw global time remaining was {p['available_s']+900:.3f} seconds; the stop is specifically a conservative planning-budget stop, not a proof that faster execution is impossible. The total forecast including elapsed work and delivery is {b['total_awake_needed_including_900s_delivery_s']/3600:.3f} hours. The N5/N6-only 64-plant design would forecast {b['N5_N6_only_2x_forecast_s']:.3f} seconds, but was not substituted after the pilot.

The original provisional forecast accidentally charged an all-key build to each selected-key draw and retained an inherited 90-minute main cap. The cap correction was recorded while the LF4 source count was still running, before calibration or any main data. The dimensional error was corrected during receipt checking, preserving the original receipt and original driver. The corrected selected-key draw term is {p['draw_forecast_before_2x']:.6f} seconds before the two-times safety factor. Neither correction changes plants, counts, bootstrap values, the .25 power threshold, the operation proxy, the conservative fibre multiplier or the delivery reserve. Both the provisional and corrected planning calculations stop the main. These are transparent planning corrections, not a regraded scaling-law test.

{summary}

All table rows are development or excluded pilot results. **Every requested main cell (N5/N6/N7 × A2/A3, both readers, eight plants each) is NOT RUN.** No main C0 means, eight-plant confidence intervals or censor estimates are claimed. A4's additional conservative forecast is about {p['optional_A4_additional_s_at_2x']/3600:.1f} hours and it was not included. No main law freeze, c fit, held-out A3/A4 prediction or Eye equality-bit placement occurred. The code's unexecuted law function is not a preregistered main result.

Exact sampler validation factorizes only proved free-suffix and initial-deck multiplicities. The brute-force prefix traversal does not claim to have individually visited trillions of full joint pairs. [Sampler proof and validation details](../results/equal_plaintext_value_v2_20261030/SAMPLER_THEORY.md) state the formula, fork interpretation, arithmetic bounds, grouped key tests and independence limits. Initial development used a full-word automaton replay; its optimized prefix traversal reproduces all six integer weight files exactly. Source draws were replayed deterministically, not resampled to improve p values. False controls use unequal symbols from all cross-body positions and add no source-conditioning restriction.

Three pending administrative handoffs (349,384,404) were folded into the ledger with hashes and their qualifications retained; only their administrative rows were read for the two excluded steps. Eleven additional administrative handoffs (377,394,395,406,407,409,411,412,413,417,419) arrived on rebase and were folded with their qualifications and hashes preserved. For excluded steps377/394/406 only those administrative handoffs were read. Their live research paths were not opened. Stage clocks and source pins are in CLOCK.jsonl/SCOPE.json; budget amendment and correction receipts preserve every planning version. No AGENTS Completed section was added.'''
 data={'verdict':'PILOT_STOP','stage0':{k:v for k,v in s0.items() if k!='forks'},'sampler':v,
 'rehearsal':{'fibres':12,'exact_set_comparisons':132,'set_differences':0,'physical_keys':sum(x['physical_keys'] for x in re['rows']),'true_nested_contain_plant':True,'false_exclude_plant':True,'cells':rehearsal},
 'pilot':{k:p[k] for k in ['calibration','max_half_width','sampler_s','counter_s','forecast_s_at_2x','source_forecast_before_2x','draw_forecast_before_2x','counter_forecast_before_2x','available_s','positive_control_detected','positive_control_exact_bits']},
 'main':{'status':'NOT_RUN','planned_plants':96,'fresh_main_plants':0,'c_fit':None,'law_verdict':None,'Eye_bit_range':None},'interpretation':interpretation,
 'next':'Precompute and authenticate the exact N7/A2–A3 source-weight tables so the calibrated main fits a fresh four-hour budget.'}
 return data

def main():
 data=assemble();pin=r.report(data);r.dump(r.H/'ASSESSMENT.json',{'verdict':data['verdict'],'report':pin,'source':r.digest(r.H/'deliver.py'),'main_plants':0,'readable_text':False,'full_rebuild':True})
 r.dump(r.H/'GENERATED_MANIFEST.json',{'files':[{'path':str(p.relative_to(r.H)),**r.digest(p)} for p in sorted(r.G.rglob('*')) if p.is_file()]})
 print(json.dumps({'verdict':data['verdict'],'report':pin,'rebuilt_routes':16}))
if __name__=='__main__':main()
