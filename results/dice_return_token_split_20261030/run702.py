#!/Users/vycdev/eyeloop/venv/bin/python
import os,sys,json,time,subprocess,hashlib,itertools,collections
from pathlib import Path
import numpy as np
import split702 as s
P=s.P; G=s.G; SRC=s.SRC
os.environ.update(EDIT_NAMESPACE='662000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle-lane3',UV_THREADPOOL_SIZE='1')
def run(limit):
 start=time.monotonic(); jobs=json.load(open(SRC/'MAIN_JOBS_1024.json')); jobmap={(q['block'],q['id']):q for q in jobs}; archived={(r['trial'],r['id']):r for r in json.load(open(SRC/'generated/main_rows.json')) if r['id'] in s.ROLES}; prot=json.load(open(SRC/'PROTOTYPES.json'))['prototypes']; records=[]; packets={}; counts=collections.Counter(); compare=0; event_path=G/('pilot_events.jsonl' if limit==16 else 'events.jsonl')
 with open(SRC/'generated/main.jsonl') as f, event_path.open('w') as ev:
  for line in f:
   p=json.loads(line)
   if p['id'] not in s.ROLES or p['block']>=limit: continue
   q=jobmap[p['block'],p['id']]; assert all(p[k]==v for k,v in q.items()); assert p['language']==('en' if p['trial']%9<3 else 'fi')==p['book']['language']; assert p['replica']==(p['block']//2)%4
   A=27 if p['language']=='en' else 30; key=p['key']; assert len(p['pt'])==len(p['S'])==9 and [len(x) for x in p['pt']]==[98,102,117,101,136,123,118,119,113]==[len(x) for x in p['S']]
   assert all(0<=x<A for a in p['pt'] for x in a) and all(0<=x<83 for a in p['S'] for x in a); assert len(key['actions'])==A and all(sorted(x)==list(range(83)) for x in key['actions']); assert s.js_hash(p['pt'])==p['source_hash'] and s.js_hash(key)==p['key_hash']
   if p['id']!='K0':
    proto=next(x for x in prot if x['id']==p['id'] and x['A']==A and x['replica']==p['replica']); assert all(key[k]==v for k,v in proto.items()); assert sorted(key['D'])==list(range(83)); assert len(set(key['read_global']))==A
   else: assert sorted(key['deck'])==list(range(83)) and len(set(key['read']))==A and all(0<=x<83 for x in key['read'])
   a=s.literal(p['pt'],p['S']); b=s.vector(p['pt'],p['S']); assert a==b; v=s.reduce(a); row=archived[p['trial'],p['id']]; assert row['language']==p['language'] and row['book']==p['book'] and row['replica']==p['replica']; assert v[:,:,1].sum(axis=1).tolist()==row['raw_hits'] and v[:,:,0].sum(axis=1).tolist()==row['raw_opportunities']; S2=int(v[:32,:,1].sum()); assert S2==row['S2']; assert (float(v[:8,:,1].sum()/S2) if S2 else None)==row['E8']
   assert s.physical(p)==p['S'] and s.physical(p,True)==p['pt']; counts['physical_encode_chars']+=1027; counts['physical_decode_chars']+=1027
   records.append({k:p[k] for k in ('block','id','trial','language','book','replica','source_hash')}|{'v':v.tolist()}); ev.write(json.dumps({'block':p['block'],'id':p['id'],'events':a},separators=(',',':'))+'\n'); counts['packets']+=1; counts['events']+=len(a)
   if p['block']<16: packets[p['block'],p['id']]=p
   # Retain one source per block for strict cross-arm agreement.
   if p['block'] not in packets: packets[p['block']]=p['pt']
   else: assert packets[p['block']]==p['pt']
 assert counts['packets']==3*limit and len(records)==3*limit
 report=s.summary(records,2000); assert not report['opportunity_mismatch_blocks']; s.dump(G/('pilot_report.json' if limit==16 else 'report.json'),report); (G/('pilot_report.md' if limit==16 else 'report.md')).write_text(s.full_markdown(report)); s.dump(G/('pilot_rows.json' if limit==16 else 'rows.json'),records)
 if limit==16:
  chosen=[q for q in jobs if q['block']<16 and q['block']%2 in (0,1) and q['block']//2<4]; assert len(chosen)==24
  jobfile=G/'replay_jobs.json'; s.dump(jobfile,chosen); path=G/'replay.jsonl'
  with path.open('w') as f: subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'replay/replay702.cjs'),str(jobfile)],check=True,stdout=f,env=os.environ)
  for line in path.open():
   new=json.loads(line); old=packets[new['block'],new['id']]; assert all(new[k]==old[k] for k in ('pt','S','key','book','source_hash','key_hash','language')); assert s.literal(new['pt'],new['S'])==s.vector(old['pt'],old['S']); compare+=1
  assert compare==24
 counts['seed_replay_originals']=compare; counts['seconds']=time.monotonic()-start; s.dump(G/('pilot_receipt.json' if limit==16 else 'census_receipt.json'),dict(counts)); print(dict(counts),flush=True)
if __name__=='__main__':
 limit=int(sys.argv[1]); s.stamp('pilot_start' if limit==16 else 'census_start'); run(limit); s.stamp('pilot_end' if limit==16 else 'census_end')
