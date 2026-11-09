"""Frozen admission, exact target selection, fresh959parents and root controls."""
from m109_1222_root import *
import numpy as np,ctypes as C
NAMS,F,E=geometry();CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
TARGET=np.asarray([50,3,8,12,16,9,2,28,22,4,29,17,18]);ORDER=['K','d1-4','d5-8','d9-16','d17-24','d25-36','d37-48','same_side','cross_side','A_A','A_B','B_B','isomorphs']
defs(ROOT/'scripts/ac1217_stage2.py',{'feats','mask','physical_metrics','unary','source_geometry','witness'},globals())
def freeze():
 clock('stage2_freeze');dump('ROOT_FREEZE1222',dict(utc=utc(),root=pin(ROOT/'scripts/m109_1222_root.py'),models=pin(ROOT/'scripts/m109_1222_models.py'),stage2=pin(Path(__file__)),marathon=pin(R/'MARATHON1222.json'),admission=dict(rule='Pinned1216 as documented and implemented in permitted1219/1217: unary F witness, joint labelling physical witness, paid counting gate,200draws/language, thirteen invertedCDF2.5-97.5bands containing target,>=10joint+mask/language',targets=TARGET.tolist(),features=ORDER),parents=dict(builder='959 NULLS_SOUND938_943',n=8,seeds=[1222290000+j for j in range(8)],protected='All independently detected isomorph blocks plus every exactISOTARGETclause. Verify actual fresh constructions before root.'),Eye_access='First and onlyStage2 cohort: frozen raw Eye and8fresh parents. Exact target selection one assertion per originalcore751clause; no S2 audit. Root unary/hall+causal copy-source relations is necessary; survivor is not proof of map realizability.',root_control_n=200,retention='At most3admitted; Eye survivors first, then total paid bits, then frozen order.',closure='Compose every directed triangular zero-offset overlap cycle on supported glyphs; report contradictions. Root propagates all selected copy-source cell relations simultaneously, including cycles. Digest states are independently relaxed, never fixed per body.'))
 checkpoint('stage2 freeze admission exact target selection and dynamic root')
def parents(eye,copies):
 ns=globals().copy();ns.update(LENGTHS=L,OFF=list(itertools.accumulate([0]+L))[:-1],OPEN=[24,24,24,5,9,5,20,20,20],digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest(),equivalent=lambda a,b:pattern(a)==pattern(b))
 def lcp(a,b):return next((t for t,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
 ns['lcp']=lcp
 for name in('independent_blocks','masks','certificate','arr','library','generate'):
  defs(ROOT/'scripts/efrt959_nulls.py',{name},ns)
 files=['scripts/m62_null_kernel.cpp','scripts/m62_null_detect.cpp'];build=run(['clang++','-O2','-std=c++17','-dynamiclib',*files,'-o',str(G/'null_938_943.dylib')],'null_builder_compile',90);assert build['code']==0
 hits=ns['independent_blocks'](eye);packets=[];certs=[]
 for j in range(8):
  disk('parent:'+str(j));ct,cert=ns['generate'](eye,1222290000+j,'938_943',hits,copies);assert cert['label']=='NULL_CERTIFIED';assert copy_precheck(ct,copies)is None;packets.append(ct);certs.append(cert)
  write(G/f'inputs/parent{j}.json',dict(ct=ct))
 dump('PARENTS1222',dict(utc=utc(),certificates=certs,sealed=[pin(G/f'inputs/parent{j}.json')for j in range(8)],builder=pin(G/'null_938_943.dylib'),all_invariants_verified=True,kept_copy_clauses=len(copies),matched_not_iid=True))
 return packets
def target():
 inherited=read(R/'PINS1222.json')['Eye_inherited_pin'];p=Path(inherited['path']);actual=pin(p);assert all(actual[k]==inherited[k]for k in('bytes','sha256'));x=read(p);eye=x.get('ct',x.get('ciphertext'));assert list(map(len,eye))==L
 old=read(R/'ISOTARGET1222.json');kept=[];dropped=[];maps=[]
 for idx,c in enumerate(old['candidates']):
  a,t,b,u,n=c['i'],c['start'],c['j'],c['other_start'],c['length'];ok=pattern(eye[a][t:t+n])==pattern(eye[b][u:u+n])
  if ok:kept.append(c|dict(clause=idx));maps.append(dict(clause=idx,mapping=dict(zip(eye[a][t:t+n],eye[b][u:u+n]))))
  else:dropped.append(c|dict(clause=idx,reason='SINGLE_FIXED_BIJECTION_ASSERTION_FALSE'))
 copies=[(c['i'],c['start'],c['j'],c['other_start'],c['length'])for c in kept]
 dump('ISOTARGET_RESULT1222',dict(utc=utc(),kept=kept,dropped=dropped,kept_count=len(kept),dropped_count=len(dropped),maps=maps,selection_rule=pin(R/'ISOTARGET1222.json'),Eye=pin(p),no_S2_audit=True))
 # Supported zero-offset triangular walks; never invent values outside a map.
 edges=[]
 for c,m in zip(kept,maps):
  f={int(a):b for a,b in m['mapping'].items()};a,b,s,u,n=c['i'],c['j'],c['start'],c['other_start'],c['length'];edges +=[(a,b,s,s+n,u-s,f,c['clause']),(b,a,u,u+n,s-u,{v:k for k,v in f.items()},c['clause'])]
 cycles=[]
 for e in edges:
  for f in edges:
   if e[1]!=f[0]or f[1]==e[0]:continue
   for q in edges:
    if q[0]!=f[1]or q[1]!=e[0]or e[4]+f[4]+q[4]!=0:continue
    lo=max(e[2],f[2]-e[4],q[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],q[3]-e[4]-f[4])
    if lo>=hi:continue
    vals=set(eye[e[0]][lo:hi]);bad=[]
    for a in vals:
     b=e[5].get(a);c=f[5].get(b);z=q[5].get(c)
     if z!=a:bad.append([a,b,c,z])
    cycles.append(dict(clauses=[e[6],f[6],q[6]],source_body=e[0],overlap=[lo,hi],supported_labels=len(vals),identity=not bad,contradictions=bad))
 dump('CLOSURE1222',dict(utc=utc(),triangular_directed_supported_cycles=cycles,identity=sum(x['identity']for x in cycles),nonidentity=sum(not x['identity']for x in cycles),scope='Exact literal composition on common aligned overlap support; no statistical independence or generic global commuting claim.'))
 return eye,copies
def main():
 start=clock('stage2_start');pushed('MARATHON1222');pushed('ROOT_FREEZE1222');ds=designs();rows=[]
 for di,d in enumerate(ds if not(R/'ADMISSION1222.json').exists()else[]):
  clock('admission:'+d['name']);disk('admission:'+d['name']);rec=dict(name=d['name'],languages={})
  for li,lang in enumerate(('EN','FI')):
   vals=[];masks=[]
   for j in range(200):
    if j%50==0:disk('admission:'+d['name']);assert clock('admission_draw')-start<2100
    seed=1222200000+di*10000+li*1000+j;pt,_=source_packet(lang,seed,book=book(lang,'panel',j));k,sig=draw(seed+9000000,d);ct=encode(d,k,sig,pt);vals.append(feats(ct));masks.append(mask(ct))
   a=np.asarray(vals);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);count=int(np.sum(inside&masks))if ok else 0
   p=G/f'outputs/admission_{d["name"]}_{lang}.json';write(p,dict(features=vals,masks=masks));rec['languages'][lang]=dict(n=200,joint_pass=count,mask_pass=sum(masks),target_misses=[ORDER[z]for z in range(13)if not lo[z]<=TARGET[z]<=hi[z]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),bulk=pin(p))
  rec['unary']=unary(d);rec['physical']=witness(d,cap=45);rec['counting']=True;rec['admitted']=rec['unary']['status']=='WITNESS'and rec['physical']['status']=='WITNESS'and all(z['joint_pass']>=10 for z in rec['languages'].values());rows.append(rec);dump('ADMISSION_PROGRESS1222',dict(rows=rows));print('ADMISSION',d['name'],rec['admitted'],[(l,z['joint_pass'],z['target_misses'])for l,z in rec['languages'].items()],rec['physical']['status'],flush=True)
 if not rows:rows=read(R/'ADMISSION1222.json')['rows']
 else:dump('ADMISSION1222',dict(utc=utc(),rows=rows,admitted=[x['name']for x in rows if x['admitted']]))
 eye,copies=target();pp=parents(eye,copies);screen=[]
 for di,(d,ad)in enumerate(zip(ds,rows)):
  if not ad['admitted']:continue
  ctr=[]
  for j in range(200):
   if j%10==0:disk('root_controls:'+d['name']);assert clock('root_control')-start<2100
   lang=('EN','FI')[j%2];pt,_=source_packet(lang,1222300000+di*1000+j,book=book(lang,'panel',j//2));k,sig=draw(1222390000+di*1000+j,d);ct=encode(d,k,sig,pt);r,dom=keyroot(d,k,ct,COPIES);inv={g:z for z,g in enumerate(sig)};assert r['status']=='SURVIVES'and all(inv[g]in zz for g,zz in dom.items());rr=root(d,ct,COPIES,True);assert rr['status']=='SURVIVES';ctr.append(dict(case=j,key=k,unknown=rr['status'],seconds=rr['seconds']))
  cp=G/f'outputs/root_controls_{d["name"]}.json';write(cp,ctr);rs=[]
  for name,ct in[('Eye',eye)]+[(f'parent{j}',p)for j,p in enumerate(pp)]:
   disk('root:'+d['name']+':'+name);rr=root(d,ct,copies,True);op=G/f'outputs/root_{d["name"]}_{name}.json';write(op,rr);rs.append(dict(packet=name,status=rr['status'],seconds=rr['seconds'],keys=rr['keys_tested'],certificate=next((x for x in rr['rows']if x.get('constraint')),None),artifact=pin(op)))
  ec=rs[0]['status'];pc=collections.Counter(x['status']for x in rs[1:]);contrast=(ec=='REJECTS'and pc['SURVIVES']>=6)or(ec=='SURVIVES'and pc['REJECTS']>=6);screen.append(dict(name=d['name'],Eye=ec,parent_counts=dict(pc),EYE_CONTRAST1222=contrast,controls=200,control_artifact=pin(cp),paid_bits=4+math.log2(math.factorial(83)),order=di,packets=rs));dump('ROOT_PROGRESS1222',dict(rows=screen));print('ROOT',d['name'],ec,dict(pc),flush=True)
 ranked=sorted([x for x in screen if x['Eye']=='SURVIVES'],key=lambda x:(x['paid_bits'],x['order']));retained=[x['name']for x in ranked[:3]]
 dump('ROOT1222',dict(utc=utc(),rows=screen,retained=retained,EYE_CONTRAST1222=any(x['EYE_CONTRAST1222']for x in screen),necessary_relaxation_only=True));dump('DEATH_CERTIFICATES1222',dict(utc=utc(),rows=[dict(name=x['name'],certificate=x['packets'][0]['certificate'],scope='Exact necessary-model rejection; all16orientations and83!names; digest values relaxed independently. First failing constraint per orientation retained in sealed output.')for x in screen if x['Eye']=='REJECTS']))
 dump('STAGE2_1222',dict(utc=utc(),seconds=clock('stage2_complete')-start,admitted=len(screen),retained=retained));checkpoint('stage2 admission fresh959parents and dynamic copy-source root contrast')
if __name__=='__main__':globals()[sys.argv[1]]()
