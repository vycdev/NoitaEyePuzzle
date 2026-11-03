"""Read-only historical depth receipts plus at most four M62 diagnostic replays."""
from dt966_common import *
from m65_nulls import null904
from m65_verify import certcheck
import numpy as np,ctypes as C
PINS={};LIB=None

def tracked(p):
 p=Path(p);PINS[str(p.relative_to(ROOT))]=sha(p);return read(p)

def certificates(base,m):
 p=base/f'EYE_{m}_NULL_CERTIFICATES.json'
 if not p.exists():p=base/'EYE_NULL_CERTIFICATES.json'
 rows=tracked(p)['rows'];out=[]
 for r in rows:
  if r.get('model',m)!=m:continue
  c=r.get('certificate',r)
  if 'seed'in c:out.append(c)
 assert len(out)==4,(str(p),m,len(out))
 return out

def m62tables(m):
 import m65_hist945_models as M
 pp=[];ii=[]
 for u in range(27):
  for v in range(27):
   deck=M.deck(m,u,v);pp.append([deck.index(y)for y in range(83)]);iv=[-1]*83
   for a,d in enumerate(M.increments(m,u,v)):iv[d]=a
   ii.append(iv)
 return np.ascontiguousarray(pp,np.int32),np.ascontiguousarray(ii,np.int32)

def m62depth(ct,arrays):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(DG/'depth966.dylib'));LIB.depth966.argtypes=[C.c_void_p]*5
 xs=np.ascontiguousarray(flatten(ct),np.int32);depth=np.zeros(9,np.int32);st=np.zeros(3,np.uint64);pp,ii=arrays;t=time.monotonic()
 assert LIB.depth966(xs.ctypes.data,pp.ctypes.data,ii.ctypes.data,depth.ctypes.data,st.ctypes.data)==0
 charge('anatomy_M62_diagnostic',time.monotonic()-t);assert st[0]==st[1]==60507
 return dict(depths=depth.tolist(),domain=int(st[0]),visited=int(st[1]),legal=int(st[2]),status='EXHAUSTIVE')

def replay_freeze():
 if(D/'REPLAY966.json').exists():return
 write(D/'REPLAY966.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_replays=True,models=['K1','K2','R1','R2'],campaign='M62',reason='M60/M61 frozen PROFILE receipts and M63-M65 outputs supply exact per-body depths. The four original M62 additive/keyword machines lack them. Only these four Eye-parent calls need instrumented replay;4/12 permitted.',domain=60507,diagnostic_source_sha256=sha(ROOT/'scripts/dt966_m62_replay.cpp'),written_model_source_sha256=sha(ROOT/'scripts/m65_hist945_models.py'),acceptance_unchanged='Full legal keys over original paid domain. Any legal Eye key is FAILED_CONTROL; stop anatomy and do not treat as new success.',nulls='Same4 original945 Eye-parent null seeds/certificates per model, no new control choice or seed.',synthetic_check='Before Eye replay: fresh map-framed natural-prose plant per model at966300000+ordinal, selected known legal key must survive all1027; one injected adjacent double is rejected. Replays emit counts/depths only.',cap_seconds=120,one_numerical_worker=True))

def inventory():
 rows=[]
 # All 20 M60/M61 machines already have independently reset depth receipts.
 p=ROOT/'results/m61_gate_eye_20261102/PROFILE_RESULTS.json'
 profile=tracked(p)['rows']
 for x in profile:
  camp,m=x['machine'].split('_');base=ROOT/('results/m60_eye_run_20261102'if camp=='M60'else'results/m61_gate_eye_20261102')
  rows.append(dict(campaign=camp,model=m,base=str(base.relative_to(ROOT)),eye_depths=[z['depth']for z in x['eyes']['rows']],null_depths=[[z['depth']for z in n['rows']]for n in x['nulls']],depth_source=str(p.relative_to(ROOT)),replay=False))
 paths=[('M62','results/marathon62_20261102','EYE_RESULTS.json'),('M63','results/marathon63_20261103','EYE_RESULTS.json'),('M63','results/m63_rest_955_20261103','EYE_REST_RESULTS.json'),('M63','results/m63_rest_955_20261103','EYE_GX_RESULTS.json'),('M63','results/cyclewalk_geometry_956_20261103','EYE_RESULTS.json'),('M64','results/marathon64_20261103','EYE_RESULTS.json'),('M65','results/marathon65_20261103','EYE_RESULTS.json'),('M65','results/m65_completion_966_20261103','EYE_RESULTS.json')]
 for camp,rel,fn in paths:
  base=ROOT/rel;doc=tracked(base/fn)
  for x in doc['rows']:
   assert x['label']=='EYE_EMPTY',('FAILED_CONTROL_OR_NONEMPTY',rel,x['model'])
   row=dict(campaign=camp,model=x['model'],base=rel,eye_depths=x.get('eye_depths',x.get('depths')),null_depths=[z['depths']for z in x.get('nulls',[])[:4]],depth_source=rel+'/'+fn,replay=camp=='M62',new_completion=rel.endswith('m65_completion_966_20261103'))
   rows.append(row)
 return rows

def classify(body,d,opening,spans):
 if d==len(body):return dict(position=d,primary='FULL_BODY',gap=None,tags=[])
 assert 0<=d<len(body);previous=[i for i,x in enumerate(body[:d])if x==body[d]];gap=d-previous[-1]if previous else None
 primary='FIRST_OCCURRENCE'if gap is None else'RETURN_GAP1'if gap==1 else'RETURN_GAP2'if gap==2 else'RETURN_GAP3_5'if gap<=5 else'RETURN_GAP6_10'if gap<=10 else'RETURN_GAP_GT10'
 tags=['SHARED_OPENING_INTERIOR'if d<opening else'EXACT_FORK'if d==opening else'POST_SHARED_OPENING']
 for s,n in spans:
  if d==s:tags.append('ISOMORPH_START')
  if d==s+n:tags.append('ISOMORPH_END')
  if s<d<s+n:tags.append('ISOMORPH_INTERIOR')
  if d in[s-1,s+n]:tags.append('ISOMORPH_BORDER')
 return dict(position=d,primary=primary,gap=gap,tags=sorted(set(tags)),label=body[d],distinct_before=len(set(body[:d])))

def main():
 checkpoint('stage2_before');classes=tracked(D/'ANATOMY_CLASSES.json');replay_freeze();t=time.monotonic();spent=used()
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/dt966_m62_replay.cpp','-o',str(DG/'depth966.dylib')],check=True)
 rows=inventory();historical=[r for r in rows if not r.get('new_completion')]
 write(D/'HISTORICAL_INVENTORY.json',dict(rows=rows,baseline_count=len(historical),new_completions=len(rows)-len(historical),prompt_count=61,qualification='Published receipts list63 M60-M65 machines before this step, versus61 in supplied context. Preserve all63 rather than silently discard two. These are literal configurations, not statistically independent families.',no_new_eye_searches_for_existing_depths=True))
 # New synthetic controls for the only new diagnostic instrument.
 from m65_source import packet
 import m65_hist945_models as M
 controls=[];arrays={}
 for j,m in enumerate(['K1','K2','R1','R2']):
  arrays[m]=m62tables(m)
  if(D/'REPLAY_SYNTHETIC_CONTROLS.json').exists():continue
  src=packet('MV2',102,966300000+j);pt=[[ABC.index(c)for c in s]for s in src['plaintext']];rng=random.Random(966310000+j);key=[rng.randrange(27),rng.randrange(27),rng.randrange(83)];ct=M.encode(m,key,pt);a=m62depth(ct,arrays[m]);assert a['legal']>0 and a['depths']==L
  bad=[b[:]for b in ct];bad[0][1]=bad[0][0];b=m62depth(bad,arrays[m]);assert b['legal']==0 and b['depths'][0]==1
  controls.append(dict(model=m,source_seed=966300000+j,key=key,plant=a,mutant=b))
 if controls:write(D/'REPLAY_SYNTHETIC_CONTROLS.json',dict(label='PASS',rows=controls))
 parent=tracked(G/'inputs/EYE_PARENT.json')['ciphertext'];validate_framing(parent);cells=[];replays=[];null_checks=[]
 for row in rows:
  camp,m=row['campaign'],row['model'];base=ROOT/row['base'];certs=certificates(base,m);nulls=[]
  for c in certs:
   cache=DG/'nulls'/f'{c["seed"]}.json'
   if cache.exists():nn=read(cache)['ciphertext']
   else:
    nn,nc=null904(parent,c['seed']);assert nn is not None;assert digest(nn)==c['null_sha256'],('FROZEN_NULL_DIGEST_MISMATCH',camp,m,c['seed']);certcheck(parent,nn,c);write(cache,dict(ciphertext=nn))
   assert digest(nn)==c['null_sha256'];nulls.append(nn);null_checks.append(dict(campaign=camp,model=m,seed=c['seed'],sha256=c['null_sha256'],verified=True))
  if row['replay']:
   name=camp+'_'+m;guard=DG/'replays'/f'{name}_STARTED.json';op=DG/'replays'/f'{name}.json'
   if guard.exists():
    assert op.exists(),('INTERRUPTED_REPLAY_NOT_RERUN',name);outs=read(op)['outputs']
   else:
    write(guard,dict(diagnostic_only=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));outs=[m62depth(x,arrays[m])for x in[parent]+nulls];write(op,dict(outputs=outs))
   assert all(o['legal']==0 for o in outs),('FAILED_CONTROL_NEW_LEGAL_KEY',m,outs);row['eye_depths']=outs[0]['depths'];row['null_depths']=[o['depths']for o in outs[1:]];replays.append(dict(machine=name,outputs=outs,original_legal=0,replay_matches=True))
  assert len(row['eye_depths'])==9 and len(row['null_depths'])==4
  spans=collections.defaultdict(list)
  for w in certs[0]['witnesses']:
   for b,s in zip(w['body_pair'],w['starts']):spans[b].append((s,w['length']))
  for typ,case,ct,ds in [('EYE',-1,parent,row['eye_depths'])]+[('NULL',i,ct,ds)for i,(ct,ds)in enumerate(zip(nulls,row['null_depths']))]:
   for b,d in enumerate(ds):cells.append(dict(machine=camp+'_'+m,campaign=camp,model=m,new_completion=row.get('new_completion',False),kind=typ,case=case,body=b,**classify(ct[b],d,OPEN[b],spans[b])))
  checkpoint('anatomy_machine_checkpoint',machine=camp+'_'+m,replay=row['replay'])
 write(D/'DEATH_CELLS.json',dict(rows=cells,classes_sha256=sha(D/'ANATOMY_CLASSES.json')));write(D/'REPLAY_RESULTS.json',dict(label='REPLAYS_AGREE',parent_replay_calls=len(replays),null_replay_calls=4*len(replays),rows=replays));write(D/'FROZEN_NULL_RECONSTRUCTION.json',dict(rows=null_checks,unique_seeds=len({r['seed']for r in null_checks}),all_digest_matches=True))
 summarize(cells,rows)
 write(D/'INPUT_PINS.json',dict(files=PINS,exact_allowlist_only=True));charge('stage2_unmetered_overhead',max(0,time.monotonic()-t-(used()-spent)));checkpoint('stage2_checkpoint',seconds=time.monotonic()-t)
 assert time.monotonic()-t<=2700,'Stage2 cap'

def summarize(cells,models):
 E=[c for c in cells if c['kind']=='EYE'];N=[c for c in cells if c['kind']=='NULL'];ec=collections.Counter(c['primary']for c in E);nc=collections.Counter(c['primary']for c in N);modal=ec.most_common(1)[0][0];majority=[]
 for camp in ['M60','M61','M62','M63','M64','M65']:
  ee=[c for c in E if c['campaign']==camp];majority.append(dict(campaign=camp,n=len(ee),modal_count=sum(c['primary']==modal for c in ee),majority=sum(c['primary']==modal for c in ee)>len(ee)/2))
 shared=ec[modal]>len(E)/2 and sum(r['majority']for r in majority)>=4
 positions=[];w3=[]
 for b in range(9):
  by=collections.Counter(c['position']for c in E if c['body']==b);positions.append(dict(body=b,counts=dict(sorted(by.items())),majority_positions=[p for p,n in by.items()if n>=len(models)/2]))
 for r in models:
  d=r['eye_depths'][5];nd=[n[5]for n in r['null_depths']]
  if d>max(nd):w3.append(dict(machine=r['campaign']+'_'+r['model'],eye=d,nulls=nd))
 summary=dict(label='ANATOMY_SHARED'if shared else'ANATOMY_DIFFUSE',machines=len(models),baseline_machines=sum(not r.get('new_completion')for r in models),new_completions=sum(bool(r.get('new_completion'))for r in models),eye_cells=len(E),null_cells=len(N),eye_primary=dict(ec),null_primary=dict(nc),modal_class=modal,eye_modal_fraction=ec[modal]/len(E),null_modal_fraction=nc[modal]/len(N),campaign_majorities=majority,eye_specific=ec[modal]/len(E)>=.5 and nc[modal]/len(N)<.1,protected_opening_deaths=sum('POST_SHARED_OPENING'not in c['tags']for c in E),post_opening_deaths=sum('POST_SHARED_OPENING'in c['tags']for c in E),eye_gaps=dict(collections.Counter(str(c['gap'])for c in E)),positions=positions,w3_above_all_four_nulls=w3,west_used_for_design=False,interpretation='A local class marks where finite candidate sets exhaust, not a proof that this ciphertext event causes failure. Shared opening values and protected nulls induce dependence and many exact matches. No independent-cipher SIGNAL.')
 write(D/'ANATOMY_RESULT.json',summary)
 lines=['# Frozen death anatomy','',f"{summary['label']}; {len(models)} machines, {len(E)} Eye body deaths and {len(N)} matched-null body deaths.",'','|Machine|Eye depths|Four-null component maximum|W3 above four nulls|','|---|---|---|---|']
 for r in models:lines.append('|'+r['campaign']+'-'+r['model']+'|'+str(r['eye_depths'])+'|'+str([max(n[b]for n in r['null_depths'])for b in range(9)])+'|'+str(r['eye_depths'][5]>max(n[5]for n in r['null_depths']))+'|')
 (D/'ANATOMY_TABLE.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':main()
