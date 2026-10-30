import os,sys,pathlib
D=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(D/'reused611'))
from common599 import *
import study599 as T
import statistics,math,collections
P=json.loads((D/'PROTOCOL.json').read_text());CELLS=P['cells'];REFS=P['references'];ORDER=P['row_order'];T.ROW_ORDER=ORDER

def select(z):
 eligible=[c for c in CELLS if c in z and z[c]['doubles']==0 and z[c]['joint_rate']>=z['K0']['joint_rate']-.05 and 45<=z[c]['S2']<=95]
 ranked=sorted(eligible,key=lambda c:(-z[c]['corner_count'],z[c]['shape_distance'],int(c.split('_')[1]),ORDER.index(c)))
 return dict(eligible=eligible,selected=ranked[0] if ranked else None)

def classify(o,n,k,tests,status=None):
 if status in ('FAILED_CONTROL','UNPOWERED','SELECTION_ONLY','NO_ELIGIBLE_CELL'):return status
 if o['corner_count']>=1 and n['corner_count']>=o['corner_count']:return 'NULL_REACHES'
 joint=o['joint_rate']>=k['joint_rate']-.05
 above=o['corner_count']>k['corner_count'] and tests['K0']['one_sided_p']<=.05
 nullabove=o['corner_count']>n['corner_count'] and tests['null']['one_sided_p']<=.05
 if o['corner_count']>=7*o['n']/64 and above and nullabove and joint:return 'CANDIDATE'
 if joint and above:return 'PARTIAL'
 if joint and 45<=o['S2']<=95 and o['corner_count']<=k['corner_count']:return 'FLOORS_KEPT_NO_ONSET'
 return 'NONE'

def finish(rs,z,c,status=None):
 if status:return dict(verdict=classify(None,None,None,None,status),weights={})
 by={(r['id'],r['trial']):r for r in rs};ts=sorted(t for id,t in by if id==c)
 vals=lambda a:[by[a,t]['group_corner'] for t in ts]
 tests={'K0':T.exact_binary(vals(c),vals('K0')),'null':T.exact_binary(vals(c),vals(c+'_NULL'))}
 verdict=classify(z[c],z[c+'_NULL'],z['K0'],tests)
 host='Letter-dependent' if c.endswith('_0') else 'Context';other='Context' if host=='Letter-dependent' else 'Letter-dependent'
 weights={host:3,'Heavy':-2,other:-1} if verdict=='CANDIDATE' else {host:1,'Heavy':-1} if verdict=='PARTIAL' else {}
 return dict(verdict=verdict,cell=c,tests=tests,weights=weights)

def table(z):return T.table(z)

def freeze(name):
 paths=list(D.glob('*.py'))+list(D.glob('*.cjs'))+[D/'PROTOCOL.json',D/'THEORY.md']+list((D/'reused611').rglob('*.py'))+list((D/'reused611').rglob('*.cjs'))
 save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(paths)]))

def scores(qs):return [T.score(q) for q in qs]

def write_scores(stage,rs):
 g=G/stage
 with (g/'scores.jsonl').open('w') as f:
  for r in rs:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
 save(stage.upper()+'_NUMERICAL_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),scores=pin(g/'scores.jsonl'),published_placements_written=False))

def aggregate(stage,rs,n):
 z=T.aggregate(rs,n);save(stage.upper()+'_SUMMARY.json',z);(D/(stage.upper()+'_TABLE.md')).write_text(table(z))
 languages={l:T.aggregate([r for r in rs if r['language']==l],n//2,l) for l in ('en','fi')};save(stage.upper()+'_LANGUAGES.json',languages)
 (D/(stage.upper()+'_LANGUAGE_TABLES.md')).write_text('\n'.join('## '+l+'\n\n'+table(languages[l]) for l in ('en','fi')))
 return z

def generate(stage,n,base,cells):
 clock(stage+'_before');g=G/stage;g.mkdir(exist_ok=False)
 jobs=[dict(id=c,trial=t,stage=stage) for t in balanced(base,n) for c in REFS+cells];save('generated/'+stage+'/jobs.json',jobs)
 start=time.monotonic();node('worker621.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock(stage+'_generate'))
 qs=T.rows(g/'packets.jsonl');ss=scores(qs);write_scores(stage,ss)
 elapsed=time.monotonic()-start
 save(stage.upper()+'_CHECKPOINT.json',dict(status='SCORED_SEALED',groups=n,packet_rows=len(qs),elapsed_seconds=elapsed,files=[pin(g/x) for x in ('jobs.json','packets.jsonl','scores.jsonl','packets.jsonl.IO.json')]))
 clock(stage+'_checkpoint');return qs,ss,elapsed
