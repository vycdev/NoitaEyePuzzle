#!/Users/vycdev/eyeloop/venv/bin/python
import collections, hashlib, json, pathlib, time, datetime, math
D=pathlib.Path('results/repeat_passage_start_placement_20261030'); G=D/'generated'
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle'); SRC=ROOT/'results/repeat_map_delay_tension_20261030/generated/main'
def dump(name,x): (D/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
# Independent hand transcription of the two published tables; tuples are body, c0 start, c0 exclusive end.
a=[(6,68,102,7,71,105),(7,34,67,8,33,66),(7,68,101,8,66,99),(1,29,57,2,34,62),(6,68,98,8,69,99)]
b=[(0,53,78,2,65,90),(1,62,87,2,37,62),(1,60,87,2,70,97),(1,32,57,2,72,97),(4,63,91,6,72,100),(4,63,91,7,75,103),(4,63,91,8,73,101),(6,82,108,7,85,111),(6,57,90,8,58,91),(6,71,99,8,72,100),(6,72,100,8,73,101),(7,74,102,8,72,100),(7,75,103,8,73,101)]
L=[98,102,117,101,136,123,118,119,113]; windows=[]
for i,s,e,j,t,u in a+b:
 assert i<j and e-s==u-t and s>=1 and t>=1 and e-1<=L[i] and u-1<=L[j]
 windows.append(dict(i=i,j=j,start=s-1,end=e-1,other_start=t-1,other_end=u-1,length=e-s))
assert len({(w['i'],w['j'],w['start'],w['end'],w['other_start'],w['other_end']) for w in windows})==18
pairs=collections.Counter((w['i'],w['j']) for w in windows); lengths=collections.Counter(w['length'] for w in windows)
target=json.loads(pathlib.Path('results/repeat_map_delay_tension_20261030/TARGET_RECOUNT.json').read_text())
assert {f'{i},{j}':pairs[i,j] for i in range(9) for j in range(i+1,9)}==target['pair_passages']
assert {str(k):v for k,v in lengths.items()}==target['passage_lengths']
starts=[x for w in windows for x in (w['start'],w['other_start'])]; n=len(starts); total=sum(starts); ss=sum(x*x for x in starts)
dump('TARGET_PROJECTION.json',dict(body_lengths=L,windows=windows,endpoint_count=n,start_sum=total,square_sum=ss,mean=[total,n],variance=[n*ss-total*total,n*n],sd=math.sqrt((n*ss-total*total)/(n*n)),pair_counts_match=True,length_histogram_match=True,coordinate_source='published A–E and additional table, c0 exclusive ends converted by subtracting one'))
print('target',total/n,math.sqrt((n*ss-total*total)/(n*n)),flush=True)
t0=time.monotonic(); manifest=json.loads(pathlib.Path('results/repeat_map_delay_tension_20261030/GENERATED_MANIFEST.json').read_text()); entries={pathlib.Path(x['path']).name:x for x in manifest['files'] if x['path'] in ['results/repeat_map_delay_tension_20261030/generated/main/'+q for q in ['jobs.json','packets.jsonl','rows.jsonl']]}; assert len(entries)==3
pins=[]
for name in ('jobs.json','packets.jsonl','rows.jsonl'):
 p=SRC/name; x=entries[name]; digest=sha(p); assert p.stat().st_size==x['bytes'] and digest==x['sha256']; pins.append(dict(path=str(p),bytes=x['bytes'],sha256=digest))
dump('INPUTS.json',dict(start='2026-10-30T11:51:29Z',named_main=pins,committed_manifest='results/repeat_map_delay_tension_20261030/GENERATED_MANIFEST.json',coordinate_note='notes/ISOMORPH_SELECTION_MATCHED_20261028.md',recount='results/repeat_map_delay_tension_20261030/TARGET_RECOUNT.json',other_dependencies='not yet authenticated',completed_at=now(),seconds=time.monotonic()-t0))
jobs=json.load(open(SRC/'jobs.json')); assert len(jobs)==45056
counts=collections.Counter(); trials={}; ids=set(); books=collections.Counter(); errors=[]
with open(SRC/'packets.jsonl') as pf, open(SRC/'rows.jsonl') as rf:
 for idx,(pstr,rstr) in enumerate(zip(pf,rf)):
  p=json.loads(pstr); r=json.loads(rstr); j=jobs[idx]; ident=(p['id'],p['trial']); assert ident not in ids; ids.add(ident)
  assert (r['id'],r['trial'])==ident==(j['id'],j['trial']) and p['stage']==r['stage']==j['stage']=='main' and not p['null']
  assert r['book']==p['book'] and r['language']==p['language']==p['book']['language']
  assert [len(x) for x in p['pt']]==L==[len(x) for x in p['S']]
  actual=hashlib.sha256(json.dumps(p['pt'],separators=(',',':')).encode()).hexdigest()
  assert actual==p['source_hash']
  source=(actual,p['source_hash'],p['language'],p['book']['id'],p['book']['start'])
  if p['trial'] in trials: assert trials[p['trial']]==source
  else: trials[p['trial']]=source; books[(p['language'],p['book']['id'])]+=1
  counts[p['id']]+=1
 assert pf.readline()=='' and rf.readline()=='' and idx+1==len(jobs)
assert counts=={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096} and len(trials)==16384
assert all(sum((a,t) in ids for a in counts)==5 for t in trials if ('R_8_0',t) in ids)
dump('AUTHENTICATION.json',dict(status='PASS_PARTIAL',counts=dict(counts),distinct_trials=len(trials),unique_arm_trial=len(ids),paired_plaintext_and_source_metadata=True,book_trials={str(k):v for k,v in books.items()},actual_plaintext_hash='sha256 compact JSON of pt, checked within each block',packet_row_job_alignment=True,source_hash_recomputed_from_actual_plaintext=True,additional_644_632_factory_authentication='not performed',completed_at=now(),seconds=time.monotonic()-t0))
