"""Pinned1216 admission; corrected copy cell sets replace unsupported34spans."""
from cs1221_root import *
emit=physical
from cs1221_sources import source_packet
from cs1221_stat import geometry,eligible
import numpy as np
NAMS,F,E=geometry();CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
TARGET=np.asarray([50,3,8,12,16,9,2,28,22,4,29,17,18]);ORDER=read(G/'cache/ADMISSION_FREEZE1216.json')['features'];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
COPIES=[(a,b,read(R/'SKELETON1221.json')['kept_offsets']['0'if a<3 else'3'])for group in(range(3),range(3,9))for a,b in itertools.combinations(group,2)]
def feats(ct):
 a=np.asarray([r[:49]for r in ct]);hit=a[AA,TT]==a[BB,TT];bins=np.searchsorted([4,8,16,24,36,48],DD);side=np.asarray([NAMS[a].startswith('east')==NAMS[b].startswith('east')for a,b in zip(AA,BB)]);sub=np.asarray([0 if b<3 else 1 if a>=3 else 2 for a,b in zip(AA,BB)])
 return [int(hit.sum()),*[int(hit[bins==j].sum())for j in range(6)],int(hit[side].sum()),int(hit[~side].sum()),*[int(hit[sub==j].sum())for j in range(3)],sum(pattern([ct[a][ALIGN[a]+o]for o in oo])==pattern([ct[b][ALIGN[b]+o]for o in oo])for a,b,oo in COPIES)]
def mask(ct):return [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
def physical_metrics(ct):
 c=collections.Counter(sum(ct,[]));forks=all(next((t for t,(x,y)in enumerate(zip(ct[a],ct[b]))if x!=y),min(L[a],L[b]))==f for(a,b),f in F.items());return dict(labels=len(c),no_doubles=all(all(a!=b for a,b in zip(r,r[1:]))for r in ct),forks=forks,mask=mask(ct),isomorphs=feats(ct)[-1],max_count=max(c.values()))
defs(ROOT/'scripts/ac1217_stage2.py',{'unary'},globals())
def source_geometry():
 p=list(range(1027));off=list(itertools.accumulate([0]+L))
 def rt(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 for cl in ties():
  a,b=cl[0];x=rt(off[a]+b)
  for c,d in cl[1:]:p[rt(off[c]+d)]=x
 cc=[[rt(off[b]+t)for t in range(n)]for b,n in enumerate(L)];neq=set()
 for(a,b),f in F.items():neq.add(tuple(sorted([cc[a][f],cc[b][f]])))
 for t in range(49):
  if not MASK[t]:neq.add(tuple(sorted([cc[0][t],cc[1][t]])))
 assert all(a!=b for a,b in neq);return cc,neq

def witness(d,cap=60):
 tick=time.monotonic();cc,neq=source_geometry();roots=sorted(set(sum(cc,[])));adj={x:set()for x in roots}
 for x,y in neq:adj[x].add(y);adj[y].add(x)
 rng=random.Random(1221350000+d['order']);key,sigma=draw(1221351000+d['order'],d);v={}
 for x in roots:v[x]=rng.choice([a for a in range(27)if all(v.get(y)!=a for y in adj[x])])
 def evaluate():
  pt=[[v[x]for x in r]for r in cc];ct=encode(d,key,sigma,pt);bad=[]
  for b,r in enumerate(ct):
   for t in range(1,len(r)):
    if r[t]==r[t-1]:bad.extend([cc[b][t],cc[b][t-1]])
  c=collections.Counter(sum(ct,[]));score=len(bad)+4*(83-len(c))+sum(max(0,x-35)for x in c.values());return score,bad,pt,ct
 cur=evaluate();steps=0
 while time.monotonic()-tick<cap:
  heartbeat('physical_witness')
  if cur[0]==0:
   m=physical_metrics(cur[3]);assert m['labels']==83 and m['forks']and m['mask']and m['isomorphs']==18 and m['no_doubles'];assert replay(d,key,sigma,cur[2])==cur[3];pp=G/f'answers/witness_{d["name"]}.json';write(pp,dict(host=d,key=key,sigma=sigma,plaintext=cur[2],ciphertext=cur[3]));return dict(status='WITNESS',seconds=time.monotonic()-tick,steps=steps,metrics=m,artifact=pin(pp))
  x=rng.choice(cur[1]or roots);old=v[x];allowed=[a for a in range(27)if a!=old and all(v[y]!=a for y in adj[x])];v[x]=rng.choice(allowed);nxt=evaluate();temp=.2+.5*(1-steps%200/200)
  if nxt[0]<=cur[0]or rng.random()<math.exp(max(-100,(cur[0]-nxt[0])/temp)):cur=nxt
  else:v[x]=old
  steps+=1
 return dict(status='UNKNOWN_CONSTRUCTION_CAP',seconds=time.monotonic()-tick,steps=steps,remaining=cur[0])

def admission(d,base_seed=1221300000):
 rec=dict(name=d['name'],languages={});panel={l:[x['book']for x in read(R/'SOURCES1221.json')['books']if x['language']==l and x['role']=='panel']for l in('EN','FI')}
 for li,l in enumerate(('EN','FI')):
  vv=[];mm=[]
  for j in range(200):
   heartbeat('admission:'+d['name']);seed=base_seed+d['order']*10000+li*1000+j;pt,_=source_packet(l,seed,book=panel[l][j%2]);k,s=draw(seed+9000000,d);ct=encode(d,k,s,pt);vv.append(feats(ct));mm.append(mask(ct))
  a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');target_ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);count=int(np.sum(inside&mm))if target_ok else 0;p=G/f'outputs/admission_{d["name"]}_{l}.json';write(p,dict(features=vv,masks=mm));rec['languages'][l]=dict(n=200,joint_pass=count,mask_pass=sum(mm),bands=list(map(list,zip(lo.tolist(),hi.tolist()))),target_misses=[ORDER[j]for j in range(len(TARGET))if not lo[j]<=TARGET[j]<=hi[j]],bulk=pin(p))
 rec['unary']=unary(d);rec['physical']=witness(d);rec['counting']=read(G/'cache/COUNTING1216.json')['pass_counting'];rec['admitted']=rec['counting']and rec['unary']['status']=='WITNESS'and rec['physical']['status']=='WITNESS'and all(x['joint_pass']>=10 for x in rec['languages'].values());dump('ADMISSION1221_'+d['name'],rec);print('ADMISSION',d['name'],rec['admitted'],[(l,x['joint_pass'],x['target_misses'])for l,x in rec['languages'].items()],rec['physical']['status'],flush=True);return rec

def freeze():
 clock('stage3_freeze');dump('ROOT_FREEZE1221',dict(utc=utc(),designs=designs(),skeleton=pin(R/'SKELETON1221.json'),rule=pin(G/'cache/ADMISSION_FREEZE1216.json'),code=[pin(ROOT/('scripts/'+p))for p in ('cs1221_admission.py','cs1221_root.py','cs1221_engine.py')],copy_feature_adaptation='Same1216n=200per language,13targets, invertedCDF2.5/97.5bands,>=10joint+mask, unary/counting/fullphysicalwitness. Only unsupported34cell copy feature and witness are evaluated on correctedS2c cell sets. Target remains18/18pair patterns; these 1or2cell patterns are weak/vacuous and do not restore the original18richpassage evidence.',selection='At most3admitted; EyeSURVIVES first then fewestextra bits then frozen order. If allreject still retain first3as requested; explicit legality calls distinct from recovery.',root_controls=200,seeds=1221400000,prior_exposure='Stage1ciphertext audit informedS2c; all-nine known geometry and roots disclosed; not held-out evidence. No source/letter fit toEye.',parents=pin(R/'PARENTS1221.json')));checkpoint('stage3 push corrected admission and disclosed root freeze')
def main():
 clock('stage3_admission_root');pushed('ROOT_FREEZE1221');ds=designs();rows=[]
 for d in ds:rows.append(admission(d))
 dump('ADMISSION1221',dict(rows=rows,admitted=[x['name']for x in rows if x['admitted']]))
 from cs1221_audit import load_packets
 raw=load_packets();packets=[raw[0]]+[(f'parent{j}',read(ROOT/x['packet']['path'])['ct'])for j,x in enumerate(read(R/'PARENTS1221.json')['rows'])];screen=[]
 for d,ad in zip(ds,rows):
  ctrl=[]
  for j in range(200):
   heartbeat('root_controls');lang=('EN','FI')[j%2];book=next(x['book']for x in read(R/'SOURCES1221.json')['books']if x['language']==lang and x['role']=='panel');pt,_=source_packet(lang,1221400000+d['order']*1000+j,book=book);k,s=draw(1221490000+d['order']*1000+j,d);ct=encode(d,k,s,pt);arcs,error=copy_arcs(d,ct);assert error is None;r,dom=keyroot(d,k,ct,arcs);inverse={g:z for z,g in enumerate(s)};assert r['status']=='SURVIVES'and all(inverse[g]in sites for g,sites in dom.items());z=root(d,ct);assert z['status']=='SURVIVES';ctrl.append(dict(case=j,key=k,known=r['status'],unknown=z['status']))
  cp=G/f'outputs/root_controls_{d["name"]}.json';write(cp,ctrl);rr=[]
  for name,ct in packets:
   heartbeat('root:'+name);r=root(d,ct);p=G/f'outputs/root_{d["name"]}_{name}.json';write(p,r);rr.append(dict(packet=name,status=r['status'],seconds=r['seconds'],keys_tested=r['keys_tested'],first_constraint=next((x.get('constraint')for x in r['rows']if x['status']=='REJECTS'),None),artifact=pin(p)))
  eye=rr[0]['status'];parents=collections.Counter(x['status']for x in rr[1:]);contrast=(eye=='SURVIVES'and parents['REJECTS']>=6)or(eye=='REJECTS'and parents['SURVIVES']>=6);row=dict(name=d['name'],admitted=ad['admitted'],Eye=eye,parent_counts=dict(parents),EYE_CONTRAST1221=contrast,controls=200,control_artifact=pin(cp),packets=rr,extra_bits=0,order=d['order']);screen.append(row);dump('ROOT_PROGRESS1221',dict(rows=screen));print('ROOT',d['name'],eye,dict(parents),contrast,flush=True)
 ranked=sorted([x for x in screen if x['admitted']],key=lambda x:({'SURVIVES':0,'UNKNOWN':1,'REJECTS':2}[x['Eye']],x['extra_bits'],x['order']));retained=[x['name']for x in ranked[:3]];dump('ROOT1221',dict(rows=screen,retained=retained,EYE_CONTRAST1221=any(x['EYE_CONTRAST1221']for x in screen)));dump('EYE_CONTRAST1221',dict(value=any(x['EYE_CONTRAST1221']for x in screen),rows=[{k:x[k]for k in('name','Eye','parent_counts','EYE_CONTRAST1221')}for x in screen]));checkpoint('stage3 admission and disclosed Eye roots under S2c')
if __name__=='__main__':{'freeze':freeze,'run':main}[sys.argv[1]]()
