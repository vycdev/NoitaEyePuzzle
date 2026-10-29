import os,sys,json,hashlib,datetime,time,subprocess,math
from pathlib import Path
sys.dont_write_bytecode=True
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import analysis as A
P=Path(__file__).resolve().parent;G=P/'generated';ROOT=P.parents[1];START=datetime.datetime.fromisoformat((P/'START_UTC.txt').read_text().strip().replace('Z','+00:00'));CAP=10800

def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);x={'stage':stage,'utc':now.isoformat(),'charged_seconds':(now-START).total_seconds()};assert x['charged_seconds']<CAP
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
def pin(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(name,x):
 def safe(o):
  if isinstance(o,float) and not math.isfinite(o):return '+inf' if o>0 else '-inf'
  if isinstance(o,list):return [safe(y) for y in o]
  if isinstance(o,dict):return {k:safe(v) for k,v in o.items()}
  return o
 (P/name).write_text(json.dumps(safe(x),indent=2,allow_nan=False)+'\n')
def rows(path):
 with open(path) as f:return [json.loads(x) for x in f]
def balanced(start,n):
 en=[];fi=[];i=start
 while min(len(en),len(fi))<n//2:
  l=en if i%9<3 else fi
  if len(l)<n//2:l.append(i)
  i+=1
 return [x for pair in zip(en,fi) for x in pair]
def jobs(stage,start,n):return [{'id':'QM8','trial':t,'control':c,'stage':stage} for t in balanced(start,n) for c in (False,True)]
def run(jobsfile,dst,io):
 e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),STEP173_IO=str(io));
 with dst.open('x') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(P/'worker.cjs'),str(jobsfile)],cwd=ROOT,env=e,stdout=f,check=True,timeout=2400)
def seal(name):return pin(G/name)
def summary(ss):
 a=[s for s in ss if not s['control']];b=[s for s in ss if s['control']];return {'original':A.cell(a),'control':A.cell(b),'languages':{c:{l:A.cell([s for s in ss if s['control']==c and s['language']==l]) for l in ('en','fi')} for c in (False,True)},'paired':A.paired(a,b)}
def validate(qs,ss):
 d={(s['trial'],s['control']):s for s in ss};checks=[]
 grouped={}
 for q in qs:grouped.setdefault(q['trial'],{})[q['control']]=q
 for trial,pair in grouped.items():
  assert set(pair)=={False,True};a,b=pair[False],pair[True];assert a['pt']==b['pt'] and a['source_hash']==b['source_hash'] and a['edits']==b['edits'];ka,kb=a['key'],b['key'];pi=kb['shuffle_pi'];assert sorted(pi)==list(range(len(pi)))
  for field in ('read','actions','pairs','mixes'):assert kb[field]==[ka[field][i] for i in pi]
  for field in ('deck','activeS','quarantine','F','N'):assert ka[field]==kb[field]
 for q in qs:
  A.independent.action_law(q['key']);assert all(all(a[t] not in a[max(0,t-4):t] for t in range(len(a))) for a in q['S']);assert sum(x['guards'] for x in q['trace'])==0
 chosen=[]
 for c in (False,True):
  for l in ('en','fi'):chosen.extend([q for q in qs if q['control']==c and q['language']==l][:4])
 for q in chosen:
  s=d[q['trial'],q['control']];assert [A.independent.physical(q['key'],z)[0] for z in q['S']]==q['pt'];v=A.independent.measure(q,A.OPEN);assert all(abs(v[k]-s[k])<=1e-9 if v[k] is not None else s[k] is None for k in v);lag,opp=A.independent.independent_lags(q['S']);assert lag==s['lag_counts'] and opp==s['opportunities'];bins=[sum(lag[x:y]) for x,y in A.EDGES];op=[sum(opp[x:y]) for x,y in A.EDGES];other=A.independent.marginal_recount(lag,opp);assert all((u==v if u is None or v is None or not math.isfinite(u) or not math.isfinite(v) else abs(u-v)<=1e-9) for u,v in zip(other,s['marginals']));checks.append({'trial':q['trial'],'control':q['control'],'language':q['language'],'physical':True,'scalars':True,'lags':True,'marginals':True})
 assert len(checks)==16
 return checks

def verify():
 p=json.loads((P/'PROTOCOL.json').read_text());assert pin(P/'PROTOCOL.json')['sha256']==(P/'PROTOCOL.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']

def draw(stage):
 verify();clock(stage+' before generation');run(G/(stage+'_jobs.json'),G/(stage+'_packets.jsonl'),G/(stage+'_io.json'));clock(stage+' generated before seal');q=rows(G/(stage+'_packets.jsonl'));io=json.loads((G/(stage+'_io.json')).read_text());p=json.loads((P/'PROTOCOL.json').read_text());allowed=set(p['node_reads'])|{str(G/(stage+'_jobs.json'))};assert set(io['reads'])<=allowed and set(io['modules'])<=set(p['node_modules']);save(stage.upper()+'_SEAL.json',seal(stage+'_packets.jsonl'));clock(stage+' sealed before score');s=[A.score(x) for x in q];
 with (G/(stage+'_scores.jsonl')).open('x') as f:
  for x in s:f.write(json.dumps(x,allow_nan=True)+'\n')
 save(stage.upper()+'_SCORE_SEAL.json',seal(stage+'_scores.jsonl'));save(stage.upper()+'_RESULT.json',summary(s));clock(stage+' scored checkpoint');return q,s

def pilot_pass(a,elapsed):
 return all(x['pass'] is True for x in a['card']['structure'].values()) and a['S2']['inside'] and a['card']['doubles']==0 and a['guards']==0 and elapsed*10<CAP-1200

def pilot():
 q,s=draw('pilot');checks=validate(q,s);save('PILOT_MECHANICS.json',{'status':'PASS','independent_checks':checks,'all_paired_source_and_key_contracts':True});z=json.loads((P/'PILOT_RESULT.json').read_text());a=z['original'];elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(); passed=pilot_pass(a,elapsed)
 save('PILOT_DECISION.json',{'status':'PASS' if passed else 'TOO WEAK','structure':{k:v['hits'] for k,v in a['card']['structure'].items()},'S2':a['S2'],'charged_seconds':elapsed,'runtime_rule':'conservative 10x elapsed fits remaining cap with 1200 seconds delivery reserve'});clock('pilot decision checkpoint');return passed

def main():
 clock('main precheck');assert json.loads((P/'PILOT_DECISION.json').read_text())['status']=='PASS';q,s=draw('main');clock('validation before');checks=validate(q,s);trials=list(dict.fromkeys(x['trial'] for x in q))[:8];chosen=[x for x in q if x['trial'] in trials];(G/'replay_jobs.json').write_text(json.dumps([{k:x[k] for k in ('id','trial','control','stage')} for x in chosen]));run(G/'replay_jobs.json',G/'replay_packets.jsonl',G/'replay_io.json');assert rows(G/'replay_packets.jsonl')==chosen;verify();p=json.loads((P/'PROTOCOL.json').read_text());io=json.loads((G/'replay_io.json').read_text());assert set(io['reads'])<=set(p['node_reads'])|{str(G/'replay_jobs.json')} and set(io['modules'])<=set(p['node_modules']);save('VALIDATION.json',{'status':'PASS','checks':checks,'replayed_pairs':8,'packets':len(q)});clock('validation checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='main':main()
