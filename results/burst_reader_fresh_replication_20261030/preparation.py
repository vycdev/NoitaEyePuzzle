import analyze as a, json, pathlib, subprocess, sys, copy, random, collections
D=a.D; g=D/'generated'; rows=[json.loads(s) for s in (g/'fixture.jsonl').open()]; n=32; ns=355000000
out=g/'preparation_empty';out.mkdir()
def route(label,bursts,scores=None):
 fixture={'label':'ARTIFICIAL '+label+'; not legal cipher draws','bursts':{str(i):{arm+('_null' if nu else ''):list(bursts) for arm in a.ARMS for nu in (False,True)} for i in range(n)},'scores':scores}
 path=out/(label+'.fixture.json');path.write_text(json.dumps(fixture)); fixture=json.loads(path.read_text())
 result,_=a.process(rows,n,ns,2000,fixture); table=out/(label+'.json');table.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 subprocess.run([sys.executable,str(D/'report.py'),str(table),str(out/(label+'.md')),'ARTIFICIAL FIXTURE'],check=True)
 assert result['fixture_label'].startswith('ARTIFICIAL') and 'ARTIFICIAL FIXTURE' in (out/(label+'.md')).read_text()
 return result
# Recount actual boundary masks, then use serialized histogram fixtures in the production scoring and report path.
S=[[0]*136 for _ in range(9)];assert a.bursts(S)==a.recount(S)==[]
S[1][24:]=[1]*112; assert not a.bursts(S)
S[1][24:26]=[1]*2;S[1][26:39]=[0]*13;S[1][39:52]=[1]*13;S[1][52]=0;S[1][53:70]=[1]*17;S[1][70]=0;S[1][71:96]=[1]*25;S[1][96]=0;S[1][97:]=[1]*39
b=a.bursts(S);assert b==a.recount(S) and all(x in b for x in (2,13,17,25)) and 39 not in b
empty=route('empty_and_censored',[]); mixed=route('completed_bins',b)
assert empty['auc']==[.5,.5] and mixed['auc']==[.5,.5]
def score(v):return {arm:([v if arm=='LF4' else 0]*n) for arm in a.ARMS}
tie=route('equal_scores',[2,13,17,25],score(0)); sep=route('separated_scores',[2,13,17,25],score(1))
assert tie['auc']==[.5,.5] and sep['auc']==[1,1] and sep['intervals']['S2_refit']==[1,1]
try:a.auc([], [1]);raise AssertionError('missing denominator accepted')
except ZeroDivisionError:pass
# Independently recompute all fold counts and refits on deterministic resamples.
m=a.validate(rows,n,ns);h={k:collections.Counter(a.recount(r['S'])) for k,r in m.items()}; base,_=a.process(rows,n,ns,0)
for f in range(8):
 for arm in a.CAND:
  assert base['spectra'][str(f)][arm]==[sum(h[i,arm,False][j] for i in range(n) if (i//2)%8!=f) for j in range(1,121)]
# Check refitted bootstrap output against a separately coded scalar scorer and direct pair counts.
import math
rng=random.Random(355200000);_,draws=a.process(rows,n,ns,12)
for d in range(12):
 ix=[rng.choice(range(0,n,2)) for _ in range(n//2)]+[rng.choice(range(1,n,2)) for _ in range(n//2)];mult=collections.Counter(ix); vals={}
 for i in range(n):
  f=(i//2)%8; probs={}
  for arm in ('LF4','LF3'):
   counts=[sum(h[j,arm,False][k]*mult[j] for j in range(n) if (j//2)%8!=f) for k in range(1,121)];den=sum(counts)+60;probs[arm]=[(x+.5)/den for x in counts]
  for arm in ('LF4','LF3'):vals[i,arm]=sum(v*math.log(probs['LF4'][k-1]/probs['LF3'][k-1]) for k,v in h[i,arm,False].items())
 z=sum((vals[i,'LF4']>vals[j,'LF3'])+.5*(vals[i,'LF4']==vals[j,'LF3']) for i in ix for j in ix)/(n*n)
 assert abs(z-draws[2][d])<1e-12
assert a.rankauc([1,1,2],[1,2,2])==a.auc([1,1,2],[1,2,2])
(D/'PREPARATION.json').write_text(json.dumps({'physical_fixture_records':len(rows),'artificial_fixtures':['empty_and_censored','completed_bins','equal_scores','separated_scores'],'fixture_route':'serialized explicit histogram/score overrides -> real scorer, bootstrap and report; physical packets validated independently first','boundary_lengths':b,'fold_integer_spectra':24,'independent_scalar_refit_draws':12,'rank_tie_check':True,'missing_denominator_rejected':True},indent=2)+'\n')
# Legal physical fixture follows the same analysis and reporting route, twice from closed packets.
r,_=a.process(rows,n,ns,2000); p=out/'physical.json';p.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');subprocess.run([sys.executable,str(D/'report.py'),str(p),str(out/'physical.md'),'PHYSICAL FIXTURE'],check=True)
r2,_=a.process([json.loads(s) for s in (g/'fixture.jsonl').open()],n,ns,2000); assert p.read_text()==json.dumps(r2,indent=2,sort_keys=True)+'\n'
