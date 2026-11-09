"""Fresh bilingual admissions followed by disclosed sealed-packet root screens."""
from ac1217_root import *
from ac1217_sources import source_packet
from ac1217_stat import geometry,eligible
import numpy as np,ast
NAMS,F,E=geometry();CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
TARGET=np.asarray([50,3,8,12,16,9,2,28,22,4,29,17,18])
ORDER=read(ROOT/'results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json')['features']
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def feats(ct):
 a=np.asarray([r[:49] for r in ct]);hit=a[AA,TT]==a[BB,TT];bins=np.searchsorted([4,8,16,24,36,48],DD)
 side=np.asarray([NAMS[a].startswith('east')==NAMS[b].startswith('east') for a,b in zip(AA,BB)])
 sub=np.asarray([0 if b<3 else 1 if a>=3 else 2 for a,b in zip(AA,BB)])
 return [int(hit.sum()),*[int(hit[bins==j].sum()) for j in range(6)],int(hit[side].sum()),int(hit[~side].sum()),*[int(hit[sub==j].sum()) for j in range(3)],sum(pattern(ct[a][s:s+n])==pattern(ct[b][t:t+n]) for a,s,b,t,n in COPIES)]
def mask(ct):return [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
def physical_metrics(ct):
 c=collections.Counter(sum(ct,[]));forks=all(next((t for t,(x,y) in enumerate(zip(ct[a],ct[b])) if x!=y),min(L[a],L[b]))==f for (a,b),f in F.items())
 return dict(labels=len(c),no_doubles=all(all(a!=b for a,b in zip(r,r[1:])) for r in ct),forks=forks,mask=mask(ct),isomorphs=feats(ct)[-1],max_count=max(c.values()),chi83=83/1027*sum(v*v for v in c.values())-1027)
def unary(d):
 i=d['index'];hist={0:[]};outputs=[]
 for t in range(49):
  if t in (0,28,36):hist={0:next(iter(hist.values()))}
  em={};nxt={}
  for s,h in hist.items():
   for a in range(27):
    g=emit(d,0,0,t,s,a);em.setdefault(g,h+[a]);nxt.setdefault(advance(d,s,a),h+[a])
  outputs.append(em);hist=nxt
  if t and (both:=outputs[t-1].keys()&outputs[t].keys()):
   g=min(both);pt=[outputs[t-1][g],outputs[t][g]];ct=encode(d,0,list(range(83)),pt);assert ct[0][-1]==ct[1][-1]
   pp=G/f'outputs/unary_{d["name"]}.json';write(pp,dict(key=0,plaintext=pt,ciphertext=ct,site=g));return dict(status='WITNESS',clock=t-1,other_clock=t,artifact=pin(pp))
 return dict(status='NO_WITNESS_FIXED_KEY',scope='Key0 only; no whole-host exclusion')
def source_geometry():
 ns=dict(L=L,TREE=[(a,b,f) for (a,b),f in F.items()],COPIES=COPIES,MASK=MASK,itertools=itertools)
 nodes=[n for n in ast.parse((ROOT/'scripts/sd1151_common.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='union_geometry']
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'read_only_geometry', 'exec'),ns);return ns['union_geometry']()
def witness(d,cap=60):
 tick=time.monotonic();cc,neq=source_geometry();roots=sorted(set(sum(cc,[])));adj={x:set() for x in roots}
 for x,y in neq:adj[x].add(y);adj[y].add(x)
 rng=random.Random(1217250000+d['index']);key,sigma=draw(1217251000+d['index'],d);v={}
 for x in roots:v[x]=rng.choice([a for a in range(27) if all(v.get(y)!=a for y in adj[x])])
 def evaluate():
  pt=[[v[x] for x in r] for r in cc];ct=encode(d,key,sigma,pt);bad=[]
  for b,r in enumerate(ct):
   for t in range(1,len(r)):
    if r[t]==r[t-1]:bad.extend([cc[b][t],cc[b][t-1]])
  c=collections.Counter(sum(ct,[]));score=len(bad)+4*(83-len(c))+sum(max(0,x-35) for x in c.values())
  return score,bad,pt,ct
 cur=evaluate();steps=0
 while time.monotonic()-tick<cap:
  if cur[0]==0:
   m=physical_metrics(cur[3]);assert m['labels']==83 and m['forks'] and m['mask'] and m['isomorphs']==18 and m['no_doubles'];assert replay(d,key,sigma,cur[2])==cur[3]
   pp=G/f'answers/witness_{d["name"]}.json';write(pp,dict(host=d,key=key,sigma=sigma,plaintext=cur[2],ciphertext=cur[3]));return dict(status='WITNESS',seconds=time.monotonic()-tick,steps=steps,metrics=m,artifact=pin(pp))
  x=rng.choice(cur[1] or roots);old=v[x];allowed=[a for a in range(27) if a!=old and all(v[y]!=a for y in adj[x])];v[x]=rng.choice(allowed);nxt=evaluate();temp=.2+.5*(1-steps%200/200)
  if nxt[0]<=cur[0] or rng.random()<math.exp(max(-100,(cur[0]-nxt[0])/temp)):cur=nxt
  else:v[x]=old
  steps+=1
 return dict(status='UNKNOWN_CONSTRUCTION_CAP',seconds=time.monotonic()-tick,steps=steps,remaining=cur[0])
def main():
 clock('stage2_start');disk('stage2');ds=read(R/'HYBRIDS1217.json')['hosts'];assert subprocess.check_output(['git','show','origin/main:results/atlascarry_1217_20261109/HYBRIDS1217.json'])==(R/'HYBRIDS1217.json').read_bytes()
 panel={l:[x['book'] for x in read(R/'SOURCES1217.json')['books'] if x['language']==l and x['role']=='panel'] for l in ('EN','FI')};rows=[]
 for d in ds:
  clock('admission:'+d['name']);disk('admission:'+d['name']);rec=dict(name=d['name'],index=d['index'],languages={})
  for li,l in enumerate(('EN','FI')):
   vv=[];mm=[]
   for j in range(200):
    seed=1217200000+d['index']*10000+li*1000+j;pt,prov=source_packet(l,seed,book=panel[l][j%2]);k,s=draw(seed+9000000,d);ct=encode(d,k,s,pt);vv.append(feats(ct));mm.append(mask(ct))
   a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');target_ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);count=int(np.sum(inside&mm)) if target_ok else 0
   pp=G/f'outputs/admission_{d["name"]}_{l}.json';write(pp,dict(features=vv,masks=mm));rec['languages'][l]=dict(n=200,joint_pass=count,mask_pass=sum(mm),bands=list(map(list,zip(lo.tolist(),hi.tolist()))),target_misses=[ORDER[j] for j in range(len(TARGET)) if not lo[j]<=TARGET[j]<=hi[j]],mean_K=float(a[:,0].mean()),bulk=pin(pp))
  rec['unary']=unary(d);rec['physical']=witness(d);rec['counting']=read(ROOT/'results/marathon108_1216_20261109/COUNTING1216.json')['pass_counting'];rec['admitted']=rec['counting'] and rec['unary']['status']=='WITNESS' and rec['physical']['status']=='WITNESS' and all(v['joint_pass']>=10 for v in rec['languages'].values());rows.append(rec)
  dump('ADMISSION_PROGRESS1217',dict(utc=utc(),rows=rows));print('ADMISSION',d['name'],rec['admitted'],[(l,r['joint_pass'],r['target_misses']) for l,r in rec['languages'].items()],rec['physical']['status'],flush=True)
 dump('ADMISSION1217',dict(late1204_feature='d37-48 at index6, target2; bands reported descriptively alongside the identical frozen1216 admission feature; no additional1204 veto',utc=utc(),rows=rows,admitted=[r['name'] for r in rows if r['admitted']],no_Eye_import_yet=True))
 # The first Eye/parent parsing in this run is the frozen disclosed screen.
 packets=load_packets();screen=[]
 for d,ad in zip(ds,rows):
  if not ad['admitted']:continue
  clock('root:'+d['name']);disk('root:'+d['name']);ctrl=[]
  for j in range(200):
   rng=random.Random(1217300000+d['index']*1000+j);pt=[[rng.randrange(27) for _ in range(n)] for n in L];k,s=draw(1217310000+d['index']*1000+j,d);ct=encode(d,k,s,pt);r,_=keyroot(d,k,ct);assert r['status']=='SURVIVES',(d['name'],j,r)
   # The whole unknown-key root also has to accept the same packet.
   z=root(d,ct);assert z['status']=='SURVIVES';ctrl.append(dict(case=j,planted_key=k,unknown_status=z['status'],known_status=r['status']))
  cp=G/f'outputs/root_controls_{d["name"]}.json';write(cp,ctrl)
  rs=[]
  for n,ct in packets:
   disk('before_solver_root:'+d['name']+':'+n);r=root(d,ct);pp=G/f'outputs/root_{d["name"]}_{n}.json';write(pp,r);rs.append(dict(packet=n,status=r['status'],seconds=r['seconds'],keys_tested=r['keys_tested'],first_rejecting_constraint=next((x.get('constraint') for x in r['rows'] if x['status']=='REJECTS'),None),artifact=pin(pp)))
  eye=rs[0]['status'];parents=collections.Counter(r['status'] for r in rs[1:]);contrast=(eye=='SURVIVES' and parents['REJECTS']>=6) or (eye=='REJECTS' and parents['SURVIVES']>=6)
  row=dict(name=d['name'],extra_bits=d['extra_bits'],Eye=eye,parent_counts=dict(parents),EYE_CONTRAST1217=contrast,controls=200,control_artifact=pin(cp),packets=rs);screen.append(row);dump('ROOT_PROGRESS1217',dict(rows=screen));print('ROOT',d['name'],eye,dict(parents),'CONTRAST',contrast,flush=True)
 ranked=sorted(screen,key=lambda x:({'SURVIVES':0,'UNKNOWN':1,'REJECTS':2}[x['Eye']],x['extra_bits'],next(j for j,d in enumerate(ds)if d['name']==x['name'])))
 retained=[] if screen and all(x['Eye']=='REJECTS' for x in screen) else [x['name'] for x in ranked[:3]]
 dump('ROOT1217',dict(utc=utc(),rows=screen,retained=retained,EYE_CONTRAST1217=any(x['EYE_CONTRAST1217'] for x in screen),Eye_exposure='Disclosed selection; necessary filter, no legal plaintext or decoding claim',root_implementation=pin(ROOT/'scripts/ac1217_root.py')))
 dump('STAGE2_1217',dict(utc=utc(),proposals=len(ds),new=2,admitted=len(screen),retained=retained,elapsed=clock('stage2_complete')))
 with (ROOT/'notes/ATLASCARRY_20261109.md').open('a') as f:f.write('\nStage2: '+str(len(screen))+' hosts pass prospective EN/FI admission; retained '+str(retained)+'. All root controls pass. Full dispositions are in ADMISSION1216 and ROOT1217. Root survival is a necessary relaxation, not a legal plaintext.\n')
 checkpoint('stage2 fresh bilingual admission and disclosed Eye parent root screens')
if __name__=='__main__':main()
