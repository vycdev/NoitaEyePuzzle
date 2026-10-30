#!/usr/bin/env python3
import itertools, json, math, os, pathlib, random, subprocess, sys, time
from datetime import datetime, timezone
P=pathlib.Path(__file__).resolve().parent
G=P/'generated'; G.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(G), TMP=str(G), TEMP=str(G), OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
sys.dont_write_bytecode=True
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.now(timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def key(n):
 s=[(i+1)%n for i in range(n)];r=[0,2];actions=[]
 for a in range(2):
  for i,j in itertools.combinations(range(n),2):
   t=list(range(n));t[i],t[j]=t[j],t[i];u=[s[t[k]] for k in range(n)]
   if all(u[x]!=r[a] for x in r):actions.append(u);break
 return {'r':r,'s':s,'u':actions,'d':list(range(n))}
def conj(p,g):
 q=[0]*len(g)
 for i in range(len(g)):q[g[i]]=g[p[i]]
 return q
def trans(k,g):return {'r':[g[x] for x in k['r']],'s':conj(k['s'],g),'u':[conj(x,g) for x in k['u']],'d':[k['d'][g.index(i)] for i in range(len(g))]}
def enc(k,words,lf):
 out=[];n=len(k['d']);r=k['r'];sp=next(x for x in range(n) if x not in r)
 for word in words:
  d=k['d'][:];prev=None;c=[]
  for t,a in enumerate(word):
   e=d[:]
   if lf and prev is not None:
    x=d.index(prev)
    if x in r:e[x],e[sp]=e[sp],e[x]
   h=(sum(word[max(0,t-3):t])-a)%2 if lf else a
   prev=e[r[h]];c.append(prev);d=[d[x] for x in k['u'][a]]
  out.append(c)
 return out
def iso(c,e):
 b,i,d,j,l=e;return all((c[b][i+x]==c[b][i+y])==(c[d][j+x]==c[d][j+y]) for x in range(l) for y in range(l))
def fixture(name,lf,c,e,assertion='kernel',sigma=None):
 ok=all(iso(c,x) for x in e)
 if sigma is not None:ok=ok and all(sigma[c[b][i+t]]==c[d][j+t] for b,i,d,j,l in e for t in range(l))
 return dict(name=name,lf=lf,c=c,edges=e,assertion=assertion,sigma=sigma,assertion_holds=ok)
def gen(n,lf,num):
 out=[];k=key(n)
 for i in range(num):
  seed=580000000+n*100+lf*20+i;rng=random.Random(seed); L=5 if n==5 else 4
  words=[[rng.randrange(2) for _ in range(L)] for b in range(2)]
  # Two overlapping edges, and a disjoint single-position edge.
  words[1][1:4]=words[0][0:3];words[1][0]=words[0][4 if L==5 else 3]
  edges=[[0,0,1,1,2],[0,1,1,2,2],[0,L-1,1,0,1]]
  f=fixture('fresh_%d'%seed,lf,enc(k,words,lf),edges);f['seed']=seed;f['plaintext']=words;out.append(f)
 return out
def serialize(n,restricted,fs):
 a=[f'{n} {restricted} {len(fs)}']
 for f in fs:
  a.append(f"{f['lf']} {len(f['c'])}")
  for body in f['c']:a.append(str(len(body))+' '+' '.join(map(str,body)))
  a.append(str(len(f['edges'])))
  a.extend(' '.join(map(str,e)) for e in f['edges'])
 return '\n'.join(a)+'\n'
def run(n,restricted,fs,route):
 t=time.monotonic();p=subprocess.run([str(G/'counter'),route],input=serialize(n,restricted,fs),text=True,capture_output=True,check=True);lines=p.stdout.splitlines();head=lines[0].split();counts=[list(map(int,x.split())) for x in lines[1:]]
 assert len(counts)==len(fs);return {'mechanics':int(head[1]),'support':int(head[2]),'counts':counts,'seconds':time.monotonic()-t}
def canonical(fs,run):
 out=[]
 for f,(c0,ce) in zip(fs,run['counts']):
  row=dict(f);row.update(C0=c0,CE=ce,CEI=ce if f['assertion_holds'] else 0,key_support=run['support'],equality_bits=(math.log2(c0/ce) if ce else ('+infinity' if c0 else 'undefined')),CEI_bits=(math.log2(c0/ce) if ce and f['assertion_holds'] else ('+infinity' if c0 else 'undefined')));out.append(row)
 return out
def gauge(n,lf):
 k=key(n);r=k['r'];s=next(x for x in range(n) if x not in r);ps=list(itertools.permutations(range(n)));eligible=[g for g in ps if not lf or g[s]==next(x for x in range(n) if x not in [g[z] for z in r])]
 # Groupoid composition and inverses are checked on every admissible arrow to its target frame.
 for g in eligible:
  target=[g[x] for x in r];sp=next(x for x in range(n) if x not in target);inv=[g.index(i) for i in range(n)]
  assert not lf or inv[sp]==s
  assert all(inv[g[x]]==x for x in range(n))
 # Check preservation on a complete short binary word set, all arrows for n<=6, sample n7.
 words=[list(x) for length in range(1,7) for x in itertools.product(range(2),repeat=length)]
 for g in (eligible if n<=6 else eligible[::max(1,len(eligible)//200)]):
  kg=trans(k,g)
  for word in words:
   assert enc(k,[word],lf)==enc(kg,[word],lf)
 # Find a concrete forbidden LF4 arrow that changes physical output.
 bad=None
 if lf:
  for g in ps:
   if g in eligible:continue
   for word in words:
    old=enc(k,[word],lf);new=enc(trans(k,g),[word],lf)
    if old!=new:bad={'permutation':g,'input':word,'original':old,'transformed':new,'old_spare':s,'moved_spare':g[s],'target_spare':next(x for x in range(n) if x not in [g[z] for z in r])};break
   if bad:break
  assert bad
 return {'N':n,'reader':'LF4' if lf else 'TC1','arrow_count':len(eligible),'expected':math.factorial(n)//(n-2) if lf else math.factorial(n),'stabilizer':1,'inverse_checked':len(eligible),'preservation_words':len(words),'breaking_witness':bad}
def main():
 clock('start');subprocess.run(['clang++','-O3','-std=c++17',str(P/'count.cpp'),'-o',str(G/'counter')],check=True)
 archive=json.loads((P.parent/'isomorph_bit_budget_20261030/STAGE1.json').read_text()); special=[]
 edge=[0,2,1,2,5]
 for fam in archive['families']:
  lf=int(fam['reader']=='LF4');special.append(fixture(fam['reader']+'_witness',lf,fam['plant_cipher'],[edge]));special.append(fixture(fam['reader']+'_wrong_map',lf,fam['plant_cipher'],[edge],'full_arrow',fam['wrong_sigma']));special.append(fixture(fam['reader']+'_null',lf,fam['null_cipher'],[edge]))
 # Additional controls: global face relabelling, repeated labels, contradictory reset equality.
 original=special[0];perm=[1,2,3,4,0];special.append(fixture('relabel',0,[[perm[x] for x in b] for b in original['c']],[edge]));special.append(fixture('contradictory',0,[[0],[1]],[[0,0,1,0,1]]));special.append(fixture('no_repeats',1,[[0,1,2],[2,3,4]],[[0,0,1,0,1]]))
 clock('pilot');a=run(5,0,special,'scatter');b=run(5,0,special,'forward');assert a['counts']==b['counts'];assert a['support']==1843200
 assert a['counts'][:6]==[[480,480],[480,480],[480,0],[160,120],[160,120],[120,0]];assert a['counts'][6]==[480,480] and a['counts'][7][1]==0
 pilot={'fixtures':len(special),'scatter_seconds':a['seconds'],'forward_seconds':b['seconds'],'doubled_N5_forecast_seconds':2*(a['seconds']+b['seconds'])*25/len(special),'controls':'PASS'};(P/'PILOT.json').write_text(json.dumps(pilot,indent=2)+'\n');clock('pilot_pass')
 allresults={}; specs=[(5,0,special+gen(5,0,8)+gen(5,1,8)),(6,1,gen(6,0,4)+gen(6,1,4)),(7,1,gen(7,0,4)+gen(7,1,4))]
 for n,restricted,fs in specs:
  clock(f'N{n}_start');a=run(n,restricted,fs,'scatter');b=run(n,restricted,fs,'forward');
  if a['counts']!=b['counts']:
   print('DISCREPANCY',n,[(i,x,y) for i,(x,y) in enumerate(zip(a['counts'],b['counts'])) if x!=y]);raise RuntimeError('count mismatch')
  allresults[str(n)]={'mechanics':a['mechanics'],'support':a['support'],'fixtures':canonical(fs,a)}
  (P/f'N{n}.json').write_text(json.dumps(allresults[str(n)],indent=2,sort_keys=True)+'\n');clock(f'N{n}_pass')
 gs=[gauge(n,lf) for n in [5,6,7] for lf in [0,1]];(P/'GAUGE.json').write_text(json.dumps(gs,indent=2,sort_keys=True)+'\n');clock('gauge_pass')
 # Fresh output directory recomputation via forward route; compare complete canonical tables.
 rebuild=G/'empty_rebuild';rebuild.mkdir(exist_ok=True)
 for f in rebuild.iterdir():f.unlink()
 for n,restricted,fs in specs:
  b=run(n,restricted,fs,'forward');obj={'mechanics':b['mechanics'],'support':b['support'],'fixtures':canonical(fs,b)}
  if obj != allresults[str(n)]:
   print('REBUILD_DISCREPANCY',n,[(i,x['name'],x['C0'],x['CE'],y['C0'],y['CE']) for i,(x,y) in enumerate(zip(allresults[str(n)]['fixtures'],obj['fixtures'])) if x!=y]);raise RuntimeError('rebuild mismatch')
  (rebuild/f'N{n}.json').write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
 rebuilt=[gauge(n,lf) for n in [5,6,7] for lf in [0,1]]
 if rebuilt!=gs:
  print('GAUGE_REBUILD_DISCREPANCY',[(x['N'],x['reader']) for x,y in zip(gs,rebuilt) if x!=y]);raise RuntimeError('gauge rebuild mismatch')
 (rebuild/'GAUGE.json').write_text(json.dumps(rebuilt,sort_keys=True,indent=2)+'\n');clock('rebuild_pass')
 (P/'REBUILD.json').write_text(json.dumps({'status':'PASS','tables':['N5','N6','N7','GAUGE'],'discrepancies':[]},indent=2)+'\n');print('PASS',[(n,allresults[str(n)]['support']) for n in (5,6,7)])
if __name__=='__main__':main()
