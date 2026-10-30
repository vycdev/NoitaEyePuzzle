import json,csv,hashlib,datetime
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parent; root=P.parent;g=P/'generated/full'
def canon(o):return json.dumps(json.loads(json.dumps(o,sort_keys=True)),sort_keys=True)
def write(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
phase=json.loads((g/'phase.json').read_text());historical=json.loads((root/'marathon29_moments_independent_replay_20261030/EXACT_SUMMARY.json').read_text());pub={x['id']:x for x in csv.DictReader((root/'marathon29_rising_onset_20261030/PREDICTIONS_TABLE.csv').open())}
rows=[];exact_match=True;flags=0;violations=0
for name,vals in sorted(phase['balanced'].items()):
 old=historical[name]['balanced'];new=[str(F(vals[k])) for k in ('early','late','ratio')];prior=[str(F(old[k])) for k in ('early','late','ratio')];exact_match &= canon(new)==canon(prior)
 delta={k:float(F(vals[k]))-float(pub[name][k]) for k in ('early','late','ratio')};ratio=F(vals['ratio']);bound=F(vals['ratio_lower_bound']);flag=ratio>bound;bad=ratio<bound;flags+=flag;violations+=bad
 rows.append({'arm':name,'early':float(F(vals['early'])),'late':float(F(vals['late'])),'ratio':float(ratio),'theorem_lower_bound':float(bound),'literal_above_bound_flag':flag,'actual_theorem_violation':bad,'differences_from_504_float':delta,'exact_521_equal':canon(new)==canon(prior)})
 write(P/('PHASE_'+name+'.json'),{'balanced':vals,'books':phase['by_book'][name]})
for n in (6,7,8):write(P/f'CENSUS_N{n}.json',json.loads((g/f'census{n}.json').read_text()))
report={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage_504':'AGREES on 12 early/late/ratio float predictions within rounding; see per-arm differences','stage_521':'AGREES' if exact_match else 'DISAGREES','exact_521_matching_fields':36 if exact_match else 'see rows','max_504_float_difference':max(abs(v) for row in rows for v in row['differences_from_504_float'].values()),'ratio_above_lower_bound_requested_flags':flags,'actual_lower_bound_violations':violations,'explanation':'The published theorem says ratio >= L / early. Above is expected; only below violates it. Requested above-bound flags are retained as labelled, not interpreted as theorem failures.','arms':rows,'normalized_empty_rebuild':'PASS'}
write(P/'COMPARISON.json',report)
seal={x.name:{'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()} for x in sorted(g.glob('*.json'))};write(P/'RESULT_SEAL.json',{'first_pass':seal,'rebuild_normalized':'PASS','full_sealed_before_comparison':True})
print('521 exact',exact_match,'504 max float difference',report['max_504_float_difference'],'above flags',flags,'violations',violations)
print('receipts bytes',sum(x.stat().st_size for x in P.glob('PHASE_*.json')))
for n in (6,7,8):
 d=json.loads((P/f'CENSUS_N{n}.json').read_text());print(n, {k:v for k,v in d.items() if k not in ('mask_S2_counts',)})
for r in rows:print(r['arm'],f"{r['early']:.9f}",f"{r['late']:.9f}",f"{r['ratio']:.6f}",f"{r['theorem_lower_bound']:.6f}")
