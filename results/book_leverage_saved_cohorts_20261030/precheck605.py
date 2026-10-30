#!/usr/bin/env python3
"""Identity-only precheck; never computes scientific outcomes or reads Eye data."""
import collections, datetime, hashlib, json, pathlib
P=pathlib.Path(__file__).resolve().parent
A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030')
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/lf4_k0_fresh_replication_20261030')
C=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030')
def rows(path):
 with path.open() as f:return [json.loads(line) for line in f]
def jobs(path):return json.loads(path.read_text())
def ids(data):
 out={}
 for x in data:
  t=x['trial']; b=x['book']; key=(t,x.get('id','K0'))
  assert key not in out and x['language']==b['language'] and isinstance(b['id'],int)
  out[key]=(b['id'],x['language'])
 return out
def count(m):
 result={}
 for (t,f),(book,lang) in m.items():
  result.setdefault(f,collections.Counter())[(lang,str(book))]+=1
 return {f:{f'{l}:{b}':n for (l,b),n in sorted(c.items())} for f,c in sorted(result.items())}
paths=[A/'generated/main/raw.jsonl',A/'generated/main/jobs.json',B/'JOBS.json',B/'generated/pilot_jobs.json',B/'generated/main_jobs.json',B/'generated/k0_pilot.jsonl',B/'generated/k0_main.jsonl',B/'generated/lf_pilot.jsonl',B/'generated/lf_main.jsonl',B/'ROWS.json',C/'generated/main/packets.jsonl',C/'generated/main/jobs.json']
pins={str(p):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths}
a=ids(rows(paths[0])); assert len(a)==384 and {t for t,_ in a}=={x['trial'] for x in jobs(paths[1])} and len(jobs(paths[1]))==384
allj=[x['trial'] for x in jobs(paths[2])]; pilot=[x['trial'] for x in jobs(paths[3])]; main=[x['trial'] for x in jobs(paths[4])]
assert len(set(allj))==64 and len(pilot)==8 and len(main)==56 and pilot==allj[:8] and main==allj[8:] and not set(pilot)&set(main)
family={}
for f,pilotpath,mainpath in [('K0',paths[5],paths[6]),('LF4-TC6',paths[7],paths[8])]:
 p=ids(rows(pilotpath)); m=ids(rows(mainpath)); assert {t for t,_ in p}==set(pilot) and {t for t,_ in m}==set(main)
 family[f]={'pilot':count(p),'nonpilot_main':count(m),'pilot_trials':pilot,'main_trials':main}
 ref=jobs(paths[9])[f]; assert len(ref)==64 and [x['trial'] for x in ref]==allj
 assert {(x['trial'],x['book']['id'],x['language']) for x in ref}=={(t,b,l) for (t,_),(b,l) in (p|m).items()}
kp=ids(rows(paths[5])); lp=ids(rows(paths[7])); km=ids(rows(paths[6])); lm=ids(rows(paths[8])); assert kp==lp and km==lm
pack=rows(paths[10]); selected=[x for x in pack if x['id'] in {'K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'} and not x['control']]
c=ids(selected); assert len(c)==320 and set(c)=={(x['trial'],x['id']) for x in jobs(paths[11])}
base={t:v for (t,f),v in c.items() if f=='K0'}
for f in ('LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'):assert {t:v for (t,g),v in c.items() if g==f}==base
for f in ('K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'):assert sum(k[1]==f for k in c)==64
out={'status':'FAILED_CONTROL','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reason':'570 n=64 per family includes 8 pilot trials; exclusion leaves 56, so both required population rules cannot hold. Frozen census cannot proceed.','pins':pins,'515_counts':count(a),'570':family,'582_counts':count(c),'582_originals':len(c),'515_originals':len(a),'scientific_scores_computed':False}
(P/'PRECHECK.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(out['reason'])
