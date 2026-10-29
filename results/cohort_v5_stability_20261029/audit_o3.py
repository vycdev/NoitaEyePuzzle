import json,collections,pathlib,sys,subprocess
sys.path.insert(0,'results/canonical_saved_card_census_20261029')
import counters as C
p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated')
o=pathlib.Path('results/cohort_v5_stability_20261029/generated').resolve()
rows=[json.loads(s) for s in (p/'confirm_packets.jsonl').open() if '"id":"O3"' in s];scores={r['trial']:r for r in map(json.loads,(p/'confirm_scores.jsonl').open()) if r['id']=='O3'}
rows.sort(key=lambda r:r['trial']); aud=[]
for lang in ('en','fi'):aud += [r for r in rows if r['language']==lang][:2]
with (o/'o3_audit_input.jsonl').open('w') as f:
 for r in aud:f.write(json.dumps({'uid':str(r['trial']),'S':r['S']})+'\n')
subprocess.run(['node','results/cohort_v5_stability_20261029/detector.cjs',str(o/'o3_audit_input.jsonl'),str(o/'o3_audit_output.jsonl')],check=True)
results=[]
for r,d in zip(aud,map(json.loads,(o/'o3_audit_output.jsonl').open())):
 s=scores[r['trial']]; calc=C.packet_score(r,d['H']); errs={}
 for k in ['flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8','doubles','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits']:
  a,b=calc[k],s[k]
  if a!=b and not(isinstance(a,(int,float)) and isinstance(b,(int,float)) and abs(a-b)<1e-9):errs[k]=[a,b]
 independent=C.independent_returns(r['S']); assert independent['lag_counts']==calc['lag_counts'] and independent['opportunities']==calc['opportunities']
 results.append({'trial':r['trial'],'language':r['language'],'differences':errs,'physical':C.physical_decode(r)})
print(json.dumps(results,indent=2)); pathlib.Path('results/cohort_v5_stability_20261029/O3_AUDIT.json').write_text(json.dumps(results,indent=2)+'\n')
