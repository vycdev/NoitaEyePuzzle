#!/usr/bin/env python3
import sys,json,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import runner329 as R
R.clock('pre-comparison seal start');p=R.P;g=R.G;freeze=json.loads((p/'FREEZE.json').read_text());
for x in freeze['code_pins']+freeze['dependency_pins']:
 assert R.digest(R.ROOT/x['path'])==x,x['path']
for s in ['packets.jsonl','scores.jsonl','report.json']:
 assert (g/('original_'+s)).read_bytes()==(g/('clean_'+s)).read_bytes(),s
report=json.loads((g/'original_report.json').read_text());toy=json.loads((g/'toy_results.json').read_text())
summary={'scope':'Complete fixed-cohort 16-group analysis; six arms and their 96 rows; historical comparisons pending','toy':toy,'validation':{'original_packets':48,'null_packets':48,'physical_characters':report['physical_chars'],'clean_rebuild_byte_identical':True,'nulls':'histograms, protected opening/fork sites, blocks under common permutation, and no doubles pass','guard_counts':report['guard_counts'],'CG8_universal_guard_inactive':report['CG8_universal_guard_inactive']},'cells':report['cells'],'physical_runs':report['runs'],'coverage_interpretation':'Marginal empirical central-95 containment, not joint packet compatibility','chronology':'The note and task exposed headlines before implementation. Toy development predated freeze; frozen code rerun reproduced it. Historical receipts closed until this seal.'}
R.write(p/'SEALED_REPORT.json',summary)
files=[p/'FREEZE.json',p/'SEALED_REPORT.json',g/'original_jobs.json',g/'original_packets.jsonl',g/'original_packets.jsonl.IO.json',g/'original_scores.jsonl',g/'original_report.json',g/'clean_jobs.json',g/'clean_packets.jsonl',g/'clean_packets.jsonl.IO.json',g/'clean_scores.jsonl',g/'clean_report.json',g/'toy_results.json',g/'frozen_toy.log']
seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'before_historical_receipt_comparison':True,'files':[R.digest(x) for x in files]};R.write(p/'RESULT_SEAL.json',seal);R.clock('pre-comparison seal checkpoint');print('SEALED',len(files))
