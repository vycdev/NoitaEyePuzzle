#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 383 serial exporter/validator. Only synthetic source/key packets."""
import os,sys,json,hashlib,importlib.util,subprocess,time,statistics,collections,itertools,copy,math
from pathlib import Path
os.environ.update({k:'1' for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE')})
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='271000000',PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent; GEN=OUT/'generated'; L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
os.environ.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'))
(GEN/'tmp').mkdir(exist_ok=True); (GEN/'cache').mkdir(exist_ok=True)
from mechanics import actions,gather,scatter,returns,opportunities
spec=importlib.util.spec_from_file_location('counter',L3/'results/canonical_saved_card_census_20261029/counters.py'); C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
OPEN=[24,24,24,5,9,5,20,20,20]; ARMS=['LF4','TC4'];START=1793319566 # 2026-10-30 00:19:26 UTC

def compact(v):return json.dumps(v,separators=(',',':'),allow_nan=False)
def write(p,v):p.write_text(compact(v)+'\n')
def rows(p):return [json.loads(x) for x in p.read_text().splitlines() if x]
def jsonl(p,x):p.write_text(''.join(compact(y)+'\n' for y in x))
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return None
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [clean(v) for v in x]
 return x
def pin(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def check_clock(stage):
 t=time.time();z={'stage':stage,'utc_epoch':t,'elapsed_seconds':t-START,'remaining_seconds':10800-(t-START)}
 with (GEN/'clock.jsonl').open('a') as f:f.write(compact(z)+'\n')
 assert z['remaining_seconds']>1200, 'delivery reserve reached'
 return z

def call(mode,src,dst):
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'bridge.cjs'),mode,str(src),str(dst)],env=os.environ,check=True)

def count(S):
 hits=[0]*64; opp=[0]*64
 for a,b in itertools.combinations(S,2):
  for i,v in enumerate(returns(a,b)):hits[i]+=v
  for i,v in enumerate(opportunities(a,b)):opp[i]+=v
 s=sum(hits[:32]);return hits,opp,s,(sum(hits[:8])/s if s else None)

def make_originals(bases):
 out=[]
 for b in bases:
  core=b['core'];deck=core['deck'];read=core['read'];tapes=core['core_pairs']
  for arm in ARMS:
   dose=8 if arm=='LF4' else 4; act=actions(core['S'],tapes,dose); bodies=[]; guards=[]
   for pt in b['pt']:
    z,g=gather(deck,read,act,pt);assert scatter(deck,read,act,pt)==(z,g)
    assert gather(deck,read,act,z,True)==scatter(deck,read,act,z,True)==(pt,g)
    assert all(a!=b for a,b in zip(z,z[1:]));bodies.append(z);guards.append(g)
   out.append(dict(id=arm,trial=b['trial'],control=False,S=bodies,pt=b['pt'],deck=deck,read=read,actions=act,tapes=tapes,shuffle=core['S'],core=core,base_key=b['key'],guards=guards,language=b['language'],book=b['book']))
 return out

def score(q):
 z=clean(C.packet_score(q,q['H']));z.update(id=q['id'],trial=q['trial'],control=q['control'],language=q['language']);return z

def nullcheck(n,q):
 P=n['null_receipt']['P'];assert sorted(P)==list(range(83))
 for i,(x,y) in enumerate(zip(n['S'],q['S'])):
  assert collections.Counter(x)==collections.Counter(y)
  assert x[:OPEN[i]+1]==y[:OPEN[i]+1] and all(a!=b for a,b in zip(x,x[1:]))
 for h in q['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert n['S'][i][start:start+h['length']]==[P[x] for x in q['S'][i][start:start+h['length']]]

def validate(qs,ss,trials):
 ids={(a+s,t) for a in ARMS for s in ('','_NULL') for t in trials}
 assert len(qs)==len(ss)==len(ids) and {(q['id'],q['trial']) for q in qs}==ids and {(q['id'],q['trial']) for q in ss}==ids
 by={(q['id'],q['trial']):q for q in qs};scores={(s['id'],s['trial']):s for s in ss}
 for q in qs:
  s=scores[q['id'],q['trial']]; hits,opp,s2,e8=count(q['S'])
  assert hits==s['lag_counts'] and opp==s['opportunities'] and (s2,e8)==(s['S2'],s['E8'])
  assert score(q)==s
  if q['control']:nullcheck(q,by[q['parent_id'],q['trial']]);continue
  assert q['actions']==actions(q['shuffle'],q['tapes'],8 if q['id']=='LF4' else 4)
  for pt,ct,g in zip(q['pt'],q['S'],q['guards']):
   assert scatter(q['deck'],q['read'],q['actions'],ct,True)==(pt,g)
   assert gather(q['deck'],q['read'],q['actions'],pt)==(ct,g)
 for t in trials:
  x,y=(by[a,t] for a in ARMS)
  for k in ('pt','deck','read','shuffle','tapes','core','base_key','book'):assert x[k]==y[k]
 return {'observations':len(qs),'original_characters':sum(sum(map(len,q['pt'])) for q in qs if not q['control'])}

def table(ss):
 out={}
 for a in ('LF4','LF4_NULL','TC4','TC4_NULL'):
  x=[s for s in ss if s['id']==a];out[a]={'n':len(x),'S2_median':statistics.median(s['S2'] for s in x),'E8_median':statistics.median(s['E8'] for s in x if s['E8'] is not None),'floors':{k:sum(s['hits'][k] for s in x) for k in C.FLOORS},'joint':sum(s['joint'] for s in x)}
 by={(s['id'],s['trial']):s for s in ss};d=[s['S2']-by['LF4',s['trial']]['S2'] for s in ss if s['id']=='TC4'];out['paired_S2']={'positive':sum(i>0 for i in d),'negative':sum(i<0 for i in d),'ties':sum(i==0 for i in d)}
 return out

def report(tab):
 lines=['# TC4/LF4 synthetic table','', '| Arm | n | S2 | E8 | floors | joint |','|---|---:|---:|---:|---|---:|']
 for a in ('LF4','LF4_NULL','TC4','TC4_NULL'):
  z=tab[a];lines.append(f"| {a} | {z['n']} | {z['S2_median']} | {z['E8_median']} | "+'/'.join(str(x) for x in z['floors'].values())+f" | {z['joint']} |")
 lines+=['',f"TC4 minus LF4 paired signs: {tab['paired_S2']}.",''];return '\n'.join(lines)

def stage(dest,trials):
 check_clock('before '+dest.name);dest.mkdir(parents=True,exist_ok=False)
 write(dest/'trials.json',trials);start=time.monotonic();call('source',dest/'trials.json',dest/'bases.jsonl'); tsource=time.monotonic()-start
 start=time.monotonic();originals=make_originals(rows(dest/'bases.jsonl'));jsonl(dest/'originals.jsonl',originals); tphysical=time.monotonic()-start
 start=time.monotonic();call('null',dest/'originals.jsonl',dest/'packets.jsonl');tnull=time.monotonic()-start
 start=time.monotonic();qs=rows(dest/'packets.jsonl');ss=[score(q) for q in qs];jsonl(dest/'scores.jsonl',ss);tscore=time.monotonic()-start
 # Serialized files are closed before reload and validation.
 start=time.monotonic();qs=rows(dest/'packets.jsonl');ss=rows(dest/'scores.jsonl');validation=validate(qs,ss,trials);tab=table(ss);write(dest/'tables.json',tab);(dest/'report.md').write_text(report(tab));tvalidate=time.monotonic()-start
 timing=dict(source=tsource,physical=tphysical,null=tnull,score=tscore,validation_and_table=tvalidate,total=tsource+tphysical+tnull+tscore+tvalidate)
 write(dest/'validation.json',{'validation':validation,'timing':timing});check_clock('checkpoint '+dest.name);return qs,ss,tab,timing

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='stage':
  dest=GEN/sys.argv[2];trials=json.loads(sys.argv[3]);stage(dest,trials)
 else:raise SystemExit('unknown mode')
