"""Synthetic-only frozen joint, column, unary and joint physical admission."""
from m106_1204_models import *
from m106_1204_sources import source_packet
from m106_1204_stat import statistic,geometry,eligible
from m106_1204_panel_source import normalize,Segmented,Continuous
import numpy as np
TARGET=np.array([50,3,8,12,16,9,2,28,22,4,29,17]);ORDER=['K','d1-4','d5-8','d9-16','d17-24','d25-36','d37-48','same_side','cross_side','A_A','B_B','A_B']
NAM,F,E=geometry();CELLS=np.array(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
@lru_cache(None)
def index():
 bins=np.searchsorted([4,8,16,24,36,48],DD);return bins,np.array([NAM[a].startswith('east')==NAM[b].startswith('east')for a,b in zip(AA,BB)]),np.array([0 if b<3 else 1 if a>=3 else 2 for a,b in zip(AA,BB)])
def feats(p):
 p=np.asarray([r[:49]for r in p]);hit=p[AA,TT]==p[BB,TT];bins,side,sub=index()
 return [int(hit.sum()),*[int(hit[bins==j].sum())for j in range(6)],int(hit[side].sum()),int(hit[~side].sum()),*[int(hit[sub==j].sum())for j in range(3)]]
def mask(ct):return [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK

def oldencode(pt,r,seed):
 rng=random.Random(seed);P=rng.choice([13,17,19,23]);k=rng.randrange(6);u=rng.randrange(1,83);e=rng.choice([x for x in range(1,82)if math.gcd(x,82)==1]);c=rng.randrange(83);tau=[rng.randrange(r)for _ in range(27)];sites=[(u*pow(a+1,e,83)+c)%83 for a in range(27)]
 return [[rankperm(((t+(tau[row[t-1]]if t else 0))%P)+P*k)[sites[a]]for t,a in enumerate(row[:49])]for row in pt]

def power(ds,round_):
 old=read(ROOT/'results/coldecay_1186_20261108/PROFILE_BANDS1186.json')['bands'];rows=[]
 books={l:next(x['book']for x in read(R/'SOURCES1204.json')['books']if x['language']==l and x['role']=='panel')for l in ('EN','FI')}
 for li,l in enumerate(('EN','FI')):
  means=[np.array([v['mean']for v in old[f][l]]+[1 if f=='T0'else .125])for f in ('T0','M1-3')]
  scale=np.array([max(1,(old['T0'][l][j]['q995']-old['T0'][l][j]['q005']+old['M1-3'][l][j]['q995']-old['M1-3'][l][j]['q005'])/10.3)for j in range(12)]+[.5])
  for fi,f in enumerate(('T0','M1-3')):
   correct=0;vs=[]
   for i in range(40):
    seed=1204090000+round_*10000+li*1000+fi*100+i;p,_=source_packet(l,seed,book=books[l]);ct=p if fi==0 else oldencode(p,3,seed+9000000);v=feats(ct)+[int(mask(ct))];pred=int(np.sum(((np.array(v)-means[1])/scale)**2)<np.sum(((np.array(v)-means[0])/scale)**2));correct+=pred==fi;vs.append(v)
   rows.append(dict(language=l,family=f,correct=correct,n=40));write(G/f'outputs/power_r{round_}_{l}_{f}.json',vs)
 prospective=[]
 for di,d in enumerate(ds):
  for li,l in enumerate(('EN','FI')):
   vv=[]
   for i in range(40):
    seed=1204080000+round_*100000+di*1000+li*100+i;p,_=source_packet(l,seed,book=books[l]);k,s=draw(seed+9000000,d);ct=encode(d,k,s,p);vv.append(dict(features=feats(ct),mask=mask(ct)))
   pp=G/f'outputs/power_r{round_}_{d["name"]}_{l}.json';write(pp,vv);prospective.append(dict(name=d['name'],language=l,n=40,mask_pass=sum(x['mask']for x in vv),bulk=pin(pp)))
 ok=all(x['correct']>=32 for x in rows);dump(f'POWER1204_R{round_}',dict(status='JOINT_POWERED'if ok else'ADMISSION_UNPOWERED',reference_rows=rows,design_pilots=prospective,source='Class/reference positive plants, no Eye or matched-null discrimination.'))
 return ok

def joint(ds,round_):
 books={l:[x['book']for x in read(R/'SOURCES1204.json')['books']if x['language']==l and x['role']=='panel']for l in ('EN','FI')};rows=[]
 for di,d in enumerate(ds):
  rec=dict(name=d['name'],languages={},paid_bits=d['total_paid_bits'])
  for li,l in enumerate(('EN','FI')):
   vv=[];mm=[];forks=[]
   for i in range(200):
    seed=1204100000+(round_-1)*100000+di*2000+li*500+i;pt,_=source_packet(l,seed,book=books[l][i%2]);key,sig=draw(seed+9000000,d);ct=encode(d,key,sig,pt);vv.append(feats(ct));mm.append(mask(ct));forks.append(all(next(t for t,(x,y)in enumerate(zip(ct[a],ct[b]))if x!=y)==f for(a,b),f in F.items()))
   a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');compatible=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);n=int(np.sum(inside&mm))if compatible else 0
   rec['languages'][l]=dict(n=200,mask_pass=sum(mm),joint_pass=n,forks_pass=sum(forks),target_compatible=compatible,target_misses=[ORDER[j]for j in range(12)if not lo[j]<=TARGET[j]<=hi[j]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),Kmean=float(a[:,0].mean()))
   pp=G/f'outputs/joint_r{round_}_{d["name"]}_{l}.json';write(pp,dict(features=vv,mask=mm,forks=forks));rec['languages'][l]['bulk']=pin(pp)
  rows.append(rec);dump(f'JOINT_PROGRESS1204_R{round_}',dict(rows=rows));print('JOINT',d['name'],{l:(r['joint_pass'],r['mask_pass'],r['target_misses'])for l,r in rec['languages'].items()},flush=True)
 return rows

def column(ds,round_):
 rows=[]
 for bi,x in enumerate([x for x in read(R/'SOURCES1204.json')['books']if x['role']=='panel']):
  text,starts=normalize((ROOT/x['body']['path']).read_text(),'A27')
  for law in ('segmented','continuous'):
   src=Segmented(text,starts)if law=='segmented'else Continuous(text)
   if law=='continuous'and not src.support['root_pairs']:
    rows.append(dict(book=x['book'],language=x['language'],law=law,status='EMPTY_SOURCE_SUPPORT',support=src.support));continue
   ks={d['name']:[]for d in ds};t0=[]
   for i in range(200):
    seed=1204060000+round_*100000+bi*3000+(1000 if law=='continuous'else 0)+i;p,_=src.packet(random.Random(seed));p=[[ABC.index(a)for a in r]for r in p];t0.append(feats(p)[0])
    for di,d in enumerate(ds):
     k,s=draw(seed+di*10000+9000000,d);ks[d['name']].append(feats(encode(d,k,s,p))[0])
   def stats(v):
    lo,hi=np.quantile(v,[.01,.99],method='inverted_cdf');return dict(q01=int(lo),q99=int(hi),median=float(np.median(v)),contains50=bool(lo<=50<=hi))
   pp=G/f'outputs/column_r{round_}_{x["book"]}_{law}.json';write(pp,dict(T0=t0,designs=ks));rows.append(dict(book=x['book'],language=x['language'],law=law,status='COMPLETE',n=200,T0=stats(t0),designs={n:stats(v)for n,v in ks.items()},bulk=pin(pp)));print('COLUMN',x['book'],law,flush=True)
  dump(f'COLUMN_PROGRESS1204_R{round_}',dict(rows=rows))
 return rows

def unary(d):
 k,sig=draw(1204040000,d);k.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9);sig=list(range(83));hist={d['initial']:[]};em=[]
 for t in range(49):
  current={}
  for s,h in hist.items():current.setdefault(before(d,s,0,t),h)
  emitted={};nxt={}
  for s,h in current.items():
   for a in range(27):
    v=0 if t==0 else d['steps'][k['tau'][d['context'][s]]];g=rankperm((t+v)%13)[a+1];emitted.setdefault(g,h+[a]);nxt.setdefault(advance(d,s,a,t),h+[a])
  em.append(emitted);hist=nxt
 for t in range(48):
  both=em[t].keys()&em[t+1].keys()
  if both:
   g=min(both);a,b=em[t][g],em[t+1][g];ct=encode(d,k,sig,[a,b]);assert ct[0][-1]==ct[1][-1]
   pp=G/f'outputs/unary_{d["name"]}.json';write(pp,dict(key=k,texts=[a,b],site=g));return dict(status='WITNESS',clock=t,site=g,witness=pin(pp),exact_reachable_independent_histories=True)
 return dict(status='EXACT_UNSAT_FIXED_MEMBER',scope='One legal AF/tau member; no whole-family exclusion.')

def proper_contract(d,seconds=12):
 # Copy coordinates share variables. Pre24consonants keep latch slow states
 # identical, so resetfast plus aligned AF offsets yields every copied core.
 import ast
 ns=dict(globals());nodes=[n for n in ast.parse((ROOT/'scripts/sd1151_common.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='union_geometry'];ns.update(TREE=[(a,b,f)for(a,b),f in F.items()],COPIES=[(i,54+3*i,j,54+3*j,34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)],MASK=MASK)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'owned_geometry','exec'),ns);cc,neq=ns['union_geometry']();roots=sorted(set(sum(cc,[])));neighbors={x:set()for x in roots}
 for a,b in neq:
  neighbors[a].add(b);neighbors[b].add(a)
 rng=random.Random(1204050000+sum(map(ord,d['name'])));k,sig=draw(1204050100+sum(map(ord,d['name'])),d);k['offsets']=[0]*9
 restrict={cc[b][t]for b in range(9)for t in range(24)}if d['name'].startswith(('LATCH','PFX'))else set()
 def permitted(x,a):
  if x not in restrict:return True
  if d['name']=='PFXORDER11':return a%11==0
  if d['name']=='PFXWORD7':return a!=26 and a%7==0
  return cls(a)==1
 allowed={x:[a for a in range(27)if permitted(x,a)]for x in roots};v={}
 for x in roots:v[x]=rng.choice([a for a in allowed[x]if all(v.get(y)!=a for y in neighbors[x])])
 tick=time.monotonic();evaluations=0
 def evaluate():
  nonlocal evaluations
  evaluations+=1;p=[[v[x]for x in r]for r in cc];ct=encode(d,k,sig,p);bad=[];score=0
  for b,r in enumerate(ct):
   for t in range(1,len(r)):
    if r[t]==r[t-1]:bad.extend([cc[b][t],cc[b][t-1]]);score+=1
  for(a,b),f in F.items():
   if next((t for t,(x,y)in enumerate(zip(ct[a],ct[b]))if x!=y),min(L[a],L[b]))!=f:score+=4;bad.extend([cc[a][f],cc[b][f]])
  for t,e in enumerate(MASK):
   if (ct[0][t]==ct[1][t])!=e:score+=4;bad.extend([cc[0][t],cc[1][t]])
  c=collections.Counter(sum(ct,[]));chi=83/1027*sum(x*x for x in c.values())-1027;score+=max(0,chi-180)/20+3*(83-len(c))+max(0,max(c.values())-35)
  return score,bad,p,ct,dict(labels=len(c),chi=chi,max_count=max(c.values()))
 cur=evaluate();stale=0
 while time.monotonic()-tick<seconds:
  if cur[0]<1e-9:
   pt,ct=cur[2:4];assert replay(d,k,sig,pt)==ct
   def pat(v):
    z={};return [z.setdefault(a,len(z))for a in v]
   copies=ns['COPIES'];checks=[pat(ct[i][s:s+n])==pat(ct[j][u:u+n])for i,s,j,u,n in copies];assert all(checks),(d['name'],'copies')
   pp=G/f'answers/contract_{d["name"]}.json';write(pp,dict(config=d,key=k,sigma=sig,plaintext=pt,ciphertext=ct));return dict(status='WITNESS',seconds=time.monotonic()-tick,evaluations=evaluations,metrics=cur[4],forks=36,mask_cells=49,isomorph_blocks=sum(checks),no_doubles=True,all83=True,physical_replay=True,artifact=pin(pp),scope='One joint reachable physical source/key, arbitraryS83naming. Adaptation of labelling-invariant, CORESCREEN2 and MASKSAT1133 contract; no numeric Eye edges fitted. Conditioning used only for this positive existence certificate, never language panels.')
  x=rng.choice(cur[1]or roots);old=v[x];aa=[a for a in allowed[x]if a!=old and all(v[y]!=a for y in neighbors[x])]
  if not aa:continue
  v[x]=rng.choice(aa);q=evaluate();temp=.15+.6*(1-stale%100/100)
  if q[0]<=cur[0]or rng.random()<math.exp(max(-100,(cur[0]-q[0])/temp)):cur=q
  else:v[x]=old
  stale+=1
 return dict(status='UNKNOWN_CONSTRUCTION_CAP',seconds=time.monotonic()-tick,evaluations=evaluations,remaining_score=cur[0])

def main(round_=1):
 began=time.monotonic();clock(f'stage2_round{round_}_start');worker_policy(f'admission_round{round_}');ds=designs(round_);controls=[]
 for di,d in enumerate(ds):
  rng=random.Random(1204001000+di+round_*100);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sig=draw(1204002000+di+round_*100,d);ct=encode(d,key,sig,pt);assert replay(d,key,sig,pt)==ct;assert feats(ct)==[statistic(ct)['K'],*statistic(ct)['Kd'],*[statistic(ct)['side'][s][0]for s in ('same','cross')],*[statistic(ct)['subtree'][s][0]for s in ('A_A','B_B','A_B')]];controls.append(dict(name=d['name'],characters=1027,replay=True))
 powered=power(ds,round_);jr=joint(ds,round_);cr=column(ds,round_);pop=[r for r in cr if r['status']=='COMPLETE'];t0all=all(not r['T0']['contains50']for r in pop);verdicts=[]
 for d,j in zip(ds,jr):
  jpass=powered and all(j['languages'][l]['joint_pass']>=10 for l in ('EN','FI'));n=sum(r['designs'][d['name']]['contains50']for r in pop);cpass=2*n>=len(pop)and t0all;u=unary(d);physical=proper_contract(d,20 if jpass and cpass else 8)
  passed=jpass and cpass and u['status']=='WITNESS'and physical['status']=='WITNESS'and d['new2020_bar_pass'];row=dict(name=d['name'],exact_new=d['exact_new'],paid_bits=d['total_paid_bits'],horizon=d['counting_horizon'],languages=j['languages'],joint_pass=jpass,column_pass=cpass,column_cells=n,populated_cells=len(pop),unary=u,labelling_core_mask=physical,admitted=passed);verdicts.append(row);dump(f'ADMISSION_PROGRESS1204_R{round_}',dict(rows=verdicts));print('ADMISSION',d['name'],jpass,cpass,u['status'],physical['status'],flush=True)
 ranking=sorted(verdicts,key=lambda x:(-min(x['languages'][l]['joint_pass'if powered else'mask_pass']for l in ('EN','FI')),x['paid_bits'],[d['name']for d in ds].index(x['name'])));admitted=[r['name']for r in ranking if r['admitted']][:3]
 dump(f'ADMISSION1204_R{round_}',dict(utc=utc(),status='JOINT_POWERED'if powered else'ADMISSION_UNPOWERED',rows=verdicts,ranked=[r['name']for r in ranking],admitted=admitted,best_near_miss=ranking[0]['name'],controls=controls,column_rows=cr,all_T0_fail=t0all,seconds=time.monotonic()-began,Eye_bytes_read=False))
 clock(f'stage2_round{round_}_complete');assert time.monotonic()-began<2400;checkpoint(f'stage2 round{round_} frozen synthetic joint column and physical admission')
if __name__=='__main__':main(int(sys.argv[1])if len(sys.argv)>1 else 1)
