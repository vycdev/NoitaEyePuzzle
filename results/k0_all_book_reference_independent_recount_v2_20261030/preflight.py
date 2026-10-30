import copy, json, random, sys, time, hashlib
from pathlib import Path
import recount as r
import historical as h
P=Path(__file__).resolve().parent; D=P/'generated/preflight_final2';D.mkdir(parents=True,exist_ok=True)
t=time.monotonic(); random.seed(540)
# Build a legal random physical key independently of the pinned constructor.
n=83; A=27; order=random.sample(range(n),n); F=order[:41]; N=order[41:]; read=F[:A]
deck=random.sample(range(n),n); S=list(range(n)); sf=random.sample(F,len(F));sn=random.sample(N,len(N))
for x,y in zip(F+N,sf+sn):S[x]=y
core=[];actions=[]
for a in range(A):
 while True:
  pairs=[random.sample(range(n),2) for _ in range(8)];pull=list(range(n))
  for x,y in pairs:pull[x],pull[y]=pull[y],pull[x]
  action=[S[x] for x in pull]
  if all(action[p]!=read[a] for p in read):break
 core.append(pairs);actions.append(action)
k={'id':'K0','H':0,'trial':1,'m':16,'guard_universally_inactive':True,'regionF':F,'regionN':N,'read':read,'deck':deck,'favorites':[deck[x] for x in F],'S':S,'shuffleCross':[],'core_pairs':core,'tapes':core,'actions':actions,'core_attempts':[1]*A,'pairs':[[random.sample(range(n),2) for _ in range(16)] for _ in range(A)],'attempts':[1]*A}
pt=[[random.randrange(A) for _ in range(114)] for _ in range(9)]
def encode(pt):
 d=deck[:]; out=[]
 for a in pt:
  out.append(d[read[a]]);d=[d[p] for p in actions[a]]
 return out
packet={'trial':1,'key':k,'pt':pt,'S':[encode(v) for v in pt]}; assert k['pairs']!=k['core_pairs']; assert r.physical(packet)==1026
fixture=D/'physical.json';r.save(fixture,packet); bad=json.loads(fixture.read_text());bad['key']['actions'][0][0],bad['key']['actions'][0][1]=bad['key']['actions'][0][1],bad['key']['actions'][0][0];r.save(D/'mutated.json',bad)
try:r.physical(json.loads((D/'mutated.json').read_text()));raise RuntimeError('mutated action accepted')
except AssertionError:pass
factory=[json.loads(s) for s in (P/'generated/fixture_runner/packets.jsonl').read_text().splitlines()];assert {x['language'] for x in factory}=={'en','fi'}
for x in factory:assert r.physical(x)==1027 and x['key']['pairs']!=x['key']['core_pairs']
base=r.controls(D/'legacy') if False else None
(D/'legacy').mkdir(exist_ok=True);base=r.controls(D/'legacy')
# Authenticate, replay and compare a full planned-size physical packet stream.
packets=[]
for i,(trial,c,b,lang) in enumerate(r.expected()):
 z=copy.deepcopy(factory[0 if lang=='en' else 1]); z['trial']=trial;z['key']['trial']=trial;z['cohort']=c;z['book']={'id':b,'language':lang,'start':0};z['language']=lang;packets.append(z)
f=D/'fixture.jsonl';f.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in packets)); digest=r.sha(f)
def replay():
 assert r.sha(f)==digest; rows=[]
 for line in f.open():
  x=json.loads(line);r.physical(x);hh,oo=r.lag_a(x['S']);assert (hh,oo)==r.lag_b(x['S']);s,e=r.values(hh)
  rows.append({z:x[z] for z in ('trial','cohort','book','language')}|{'hits':hh,'opportunities':oo,'S2':s,'E8':e})
 r.identity(rows);return rows
rows=replay(); x=r.aggregate(rows);view=h.historical_view(x)
summary={'tables':{},'language':view['language']};supp={'books':view['books']}
for size,tab in view['tables'].items():
 bands=copy.deepcopy(tab['bands']);bands['E8_conditional']=bands['E8'];summary['tables'][size]={'cohorts':tab['cohorts'],'bands':bands,'windows':tab['windows']}
scores=[{**z,'lag_counts':z['hits']} for z in rows]
assert not h.compare(view,summary,supp,scores,rows)
for kind in ('count','quantile','score'):
 a=copy.deepcopy(summary);b=copy.deepcopy(scores)
 if kind=='count':a['tables']['8']['windows']['S2_50_85']['misses']+=1
 if kind=='quantile':a['tables']['8']['bands']['S2']['nearest_rank'][0]+=1
 if kind=='score':b[0]['lag_counts'][0]+=1
 assert h.compare(view,a,supp,b,rows)
r.save(D/'own.json',x);(D/'numerical.txt').write_text(r.render(x));rebuilt=r.aggregate(replay());r.compare(x,rebuilt,r.render(rebuilt))
# Exact output equality, not manifests, detects rehashed mutations.
bad=copy.deepcopy(rebuilt);bad['bootstrap']['8']['S2_low'][0]+=1;r.save(D/'rehash_fault.json',bad);r.sha(D/'rehash_fault.json')
try:r.compare(x,json.loads((D/'rehash_fault.json').read_text()),r.render(bad));raise RuntimeError('rehash fault accepted')
except AssertionError:pass
# Endpoints and missing values pass through the same aggregate route.
for name,(lo,hi) in r.WINDOWS.items():
 z=r.fixture(False);key='S2' if name.startswith('S2') else 'E8'
 for i,row in enumerate(z):row[key]=lo if (i//8)%2==0 else hi
 assert r.aggregate(z,False)['cohorts'][0]['misses'][name]['misses']==0
z=r.fixture(False);z[0]['E8']=None;agg=r.aggregate(z)
assert agg['cohorts'][0]['misses']['E8']['undefined']==1 and agg['cohorts'][1]['misses']['E8']['undefined']==1
r.save(P/'PREFLIGHT.json',{'status':'PASS','seconds':time.monotonic()-t,'independent_physical_characters':1026,'factory_languages':['en','fi'],'factory_characters':2054,'planned_physical_groups':len(rows),'planned_raw_sha256':digest,'legacy_controls':base,'checks':['independent arbitrary labels and differing action metadata','serialized mutated action rejected','factory EN/FI full packets','full disk authentication physical lag aggregate paired bootstrap schema comparison renderer and empty rebuild','rehashed bootstrap mutation rejected']})
print('PASS',time.monotonic()-t)
