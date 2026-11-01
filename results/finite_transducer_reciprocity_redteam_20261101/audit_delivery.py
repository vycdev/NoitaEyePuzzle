"""Post-seal accounting/history/ledger administration; no science execution."""
import sys,json,hashlib,itertools,subprocess,datetime
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent;ROOT=D.parents[1];H=ROOT/'results/finite_transducer_reciprocity_20261101'
def read(p):return json.loads(p.read_text())
def dump(name,obj):(D/name).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
if sys.argv[1]=='audit':
 own=read(D/'SUMMARY.json');pre=read(D/'PRELAUNCH_RESERVE.json');full=dict(constructions=11000,labels=850000,transitions=100000,pairs=10000,graphs=10000,certificates=100000,parser=250000,bytes=4000000)
 # Original prelaunch remaining contains six actual catalogues plus controls,
 # oracle and both comparisons. Add EIGHT ADDITIONAL undrawn catalogue bounds.
 joint={k:dict(total=v['spent']+v['remaining']+v['delivery']+8*full[k],cap=v['cap']) for k,v in pre['dimensions'].items()}
 bad={k:v for k,v in joint.items() if v['total']>v['cap']}
 assert bad=={'constructions':{'total':162700,'cap':150000},'labels':{'total':12900000,'cap':12000000}}
 prep=read(D/'DOMAIN_PREFLIGHT.json')['accounting']
 repeats=dict(source_expansions=2,each_source_constructions=prep['constructions'],total_source_constructions=2*prep['constructions'],frozen_preparation_construction_envelope=300,input_table_reads=2,conservative_input_parser_visits=2*(D/'INPUT_TABLES.json').stat().st_size,frozen_preparation_parser_envelope=30000,gate='PREPARATION_COMPONENT_ENVELOPE_MISS',correction='Charged in final actual totals; original frozen envelope NOT repaired')
 dump('PREPARATION_REVISITS.json',repeats)
 allowance=dict(constructions=repeats['total_source_constructions'],labels=400000,transitions=10000,pairs=1000,graphs=3000,certificates=0,parser=repeats['conservative_input_parser_visits']+1000000,bytes=30100000)
 actual={k:v+allowance[k] for k,v in own['science_accounting'].items()}
 verdict=dict(utc=now(),status='USEFUL_PARTIAL_REQUIRED_RESERVE_GATE_FAILED_DISCOVERED_AFTER_MAIN',theorem='INDEPENDENTLY_VERIFIED',complete_finite_domain='NUMERICAL_REPLICATION_COMPLETE',original_nominal_forecasts_retained=True,original_literal_doubled_forecast_passed=True,joint_actual_six_plus_eight_additional_reserve=joint,failed_required_dimensions=bad,preparation_component_miss=repeats,main='EXECUTED_AFTER_INSUFFICIENT_AUTHORIZATION_CHECK; numerical outputs retained; NO compliant main/whole-task credit',postpilot_scientific_repairs=0,smaller_rescue_domains=0,further_science='STOPPED',actual_with_preparation_and_delivery_allowances=actual,conservative_inclusive_cpu=own['conservative_inclusive_cpu'],planner='COMPLETED848/NEXT_DUE853; no851renewal',owner_gate='98% plus proven equivalence unchanged/unused',readable_eye_text=False)
 dump('RESERVE_AUDIT_FAILURE.json',verdict);dump('FINAL_VERDICT.json',verdict)
 # Only sealed output normalization, not a new certificate proof/consumer run.
 certs=[json.loads(line) for line in (D/'generated/main_a/certificates.jsonl').read_text().splitlines()]
 historical=read(H/'CERTIFICATES.json');summary=read(H/'SUMMARY.json');mutants=read(H/'MUTANTS.json');inputs=read(D/'INPUT_TABLES.json');byid={m['id']:m for m in inputs};comparisons=[]
 for c,h in zip(certs,historical):
  m=byid[c['id']];pairs=sorted(n['pair'] for n in c['nodes']);unreachable=[list(p) for p in itertools.product(range(m['Q']),repeat=2) if list(p) not in pairs]
  edges=sorted([*n['pair'],a,b,z,*v] for n in c['nodes'] for a,b,z,v in n['edges']);parents=sorted([*n['pair'],n['word']] for n in c['nodes'])
  checks=dict(id=c['id']==h['model'],decision=c['decision']==h['verdict'],witness=c['witness']==h['witness'],pairs=pairs==sorted(h['pairs']),unreachable=unreachable==sorted(h['unreachable']),edges=edges==sorted(h['edges']),parents=parents==sorted(h['parents']))
  comparisons.append(dict(id=c['id'],checks=checks))
 counts=dict(models=(own['models'],summary['models']['models']),traces=(own['traces'],summary['models']['traces']),yes=(own['yes'],summary['models']['yes']),no=(own['no'],summary['models']['no']),extra=(own['added'],summary['extra_witness_traces']),reachable_pairs=(own['reachable_pairs'],summary['reachable_pair_total']),edges=(own['labelled_edges'],summary['models']['edges']),oracle=(own['oracle_words'],summary['oracle_words']))
 own_obs=read(D/'generated/main_a/decisions.jsonl')
 counts['source_disagreements']=(own_obs['source_fail'],summary['consumer']['source_disagreements'])
 dump('HISTORICAL_COMPARISON.json',dict(utc=now(),own_full_seal_utc=read(D/'SCIENCE_SEALED.json')['utc'],counts=counts,witness_lengths_equal=own['witness_lengths']==summary['exact_witness_length_counts'],all_counts_equal=all(a==b for a,b in counts.values()),certificates_compared=len(comparisons),expected_comparisons=148*7,all_certificate_fields_equal=len(certs)==len(historical)==148 and all(all(x['checks'].values()) for x in comparisons),comparisons=comparisons,mutants=dict(second_changed=(1208-own['mutants']['mutant_second']['unchanged'],mutants['second']['changed']),inverse_changed=(1208-own['mutants']['mutant_inverse']['unchanged'],mutants['inverse']['changed']),unchanged=(896,mutants['second']['unchanged'],mutants['inverse']['unchanged']),inverse_actual_source_failures=(own['mutants']['mutant_inverse']['mismatch_keys']['recovered'],mutants['inverse']['consumer']['inverse_failures'])),byte_sizes='Independent schemas differ: own1052953 vs historical993186; no equality required',hidden_state_counters='Historical400/402update violations not equated to own per-field/per-row counts',proof='Composition criterion, finite closure, shortest bound and recovered-source inverse agree. No850scientific executable or bulk used.',historical_inputs={str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (H/'PROOF.md',H/'SUMMARY.json',H/'CERTIFICATES.json',H/'MUTANTS.json')}))
 print('AUDIT_FAILURE_RECORDED; historical normalized fields',sum(sum(x['checks'].values()) for x in comparisons),'/',148*7)
elif sys.argv[1]=='fold':
 provenance=[];folds=[]
 for step in (849,850):
  rel=f'notes/pending/step{step}_IDEAS_ROWS.md';p=ROOT/rel;raw=p.read_text();record=dict(step=step,path=rel,sha256=sha(p),blob=git('rev-parse','HEAD:'+rel),last_source_commit=git('log','-1','--format=%H','--',rel))
  provenance.append(record)
  heading=f'## Step851 fold of committed step{step} handoff\n\nOriginal source `{rel}`, SHA256 `{record["sha256"]}`, Git blob `{record["blob"]}`, last source commit `{record["last_source_commit"]}`. Text and qualifications retained; only relative report links are rebased from `pending/` into `notes/`.\n\n'
  folds.append(heading+raw.replace('](../','](')+'\n');p.unlink()
 dump('FOLDED_HANDOFFS.json',provenance)
 (D/'FOLDED_HANDOFFS_TEXT.md').write_text('\n'.join(folds).rstrip()+'\n')
 print('FOLDED source handoffs recorded; ledger insertion follows')
else:raise SystemExit('mode')
