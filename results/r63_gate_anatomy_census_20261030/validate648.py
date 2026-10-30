import collections,datetime,json,os,pathlib,subprocess,time
import census648 as C
from slow648 import discover
from slow_graph648 import recount
start=time.monotonic();assert time.time()+1200<1793366076
packets=list(C.load_selected());by={}
for p in packets:by.setdefault(p['trial'],{})[p['id']]=p
rows={(r['trial'],r['id']):r for r in json.loads((C.G/'rows.json').read_text())}
selected=[]
for lang in ('en','fi'):selected.extend(sorted(t for t in by if by[t]['R_6_3']['language']==lang)[:8])
assert len(set(selected))==16 and len({by[t]['R_6_3']['book']['id'] for t in selected})==9
for t in selected:
 for arm in C.ARMS:
  p=by[t][arm]; assert discover(p['S'])==p['H'],(t,arm,'discovery')
  g=recount(p['S'],p['H']);r=rows[t,arm]
  for key in g:assert g[key]==r[key],(t,arm,key,g[key],r[key])
# Disjoint from the four pilot blocks, four per language.
pilot=set(json.loads((C.ROOT/'PILOT_INPUT.json').read_text())['trials']);regen=[]
for lang in ('en','fi'):regen.extend([t for t in sorted(by) if by[t]['R_6_3']['language']==lang and t not in pilot][:4])
assert len(regen)==8
jobs=[{'id':arm,'stage':'confirmation','trial':t} for t in regen for arm in ('K0','R_6_3')]
jobs_path=(C.G/'validation_jobs.json').resolve();jobs_path.write_text(json.dumps(jobs))
rebuilt=(C.G/'validation_regenerated.jsonl').resolve();assert not rebuilt.exists()
env=dict(os.environ,NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/public',EDIT_NAMESPACE='632000000')
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(C.ROOT/'generator648.cjs'),str(jobs_path),str(rebuilt),'1793366076'],check=True,env=env)
new={(x['trial'],x['id']):x for x in map(json.loads,rebuilt.read_text().splitlines())}
for t in regen:
 for arm in C.ARMS:
  p=by[t][arm];assert new[t,arm]==p
  z=C.measure(new[t,arm]);assert z==rows[t,arm]
 for arm in ('K0','R_6_3'):
  p=by[t][arm]
  for pt,ct in zip(p['pt'],p['S']):assert C.codec(p['key'],pt)==ct and C.codec(p['key'],ct,True)==pt
 C.null_checks(by[t]['R_6_3'],by[t]['R_6_3_NULL'])
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,'slow_trials':selected,'slow_carrier_ids':[[t,a] for t in selected for a in C.ARMS],'slow_books':sorted({by[t]['R_6_3']['book']['id'] for t in selected}),'slow_discovery_and_all_graph_fields':'PASS','regeneration_trials':regen,'regeneration_exact_packets_rows':24,'physical_original_characters':8*2*1027,'nulls_histogram_protection_no_doubles':8}
(C.ROOT/'VALIDATION.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps(receipt,indent=2))
