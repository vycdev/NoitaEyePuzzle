"""Frozen second tier, owned950/951 runners; no earlier Eye runner imported."""
from dnam961_common import *
from dnam961_fresh_sources import natural,BOOKS,ABC
from dnam961_parents import standin,structural
import random,collections,shutil,concurrent.futures,multiprocessing

def freeze():
 clock('stage5_freeze_before');assert len(read(R/'GATE_RESULTS.json')['cells'])==84
 if read(R/'EYE_RESULTS.json').get('stopped_on_candidate'):raise RuntimeError('STOPPED_ON_MAIN_EYE_CANDIDATE')
 cells=[dict(cell='H2_CE',rule='H2',variant='CE',backend='frame'),dict(cell='T1_CT',rule='T1',family='CT',backend='name')]
 cells += [dict(cell=f'{r}_{v}',rule=r,variant=v,backend='frame')for v,rs in [('CE',['T1','H3','B3','L1','B2']),('CP',['T1','B3','L1','B2']),('O9',['T1','H3','B3','L1','B2']),('O1',['H3']),('PR',['L1'])]for r in rs]
 for i,c in enumerate(cells):c['seedbase']=961500000+i*4000
 cfg=dict(cells=cells,declared_count=18,count_correction='Task says16 framing cells but explicitly lists17:6CE+4CP+5O9+1O1+1L1_PR. All17 are included, plus951T1_CT. L1_PR was an incomplete gate, distinct from16 budget-truncated pilot cells.',ranking='H2_CE first;T1_CT next;remaining CE,CP,O9,O1,L1_PR in stated rule order',forecasts='One fresh natural plant/one certified synthetic-parent null, w[0]supplied only,30s each. 1.5*elapsed*unknown_rank_count/covered_supplied_count+2sec. Forecast>900s deferred. Fresh four-book8-case gate, original950/951success and946v3 forB2, same cap per gate/Eye/null search. Rolling13case reservations,120seconds closeout reserve.',books=BOOKS[27],source_sha256=sha(R/'SOURCES_R2.json'),parent_files={p:sha(ROOT/p)for p in ['scripts/frame950_engine.cpp','scripts/frame950_native.py','scripts/frame950_independent.cpp','scripts/frame950_model.py','scripts/naming951_engine.cpp','scripts/naming951_native.py','scripts/naming951_independent.cpp','scripts/naming951_model.py','results/framing_variants_20261103/MENU_FREEZE.json','results/naming_nonaffine_20261103/MENU_FREEZE.json']},frozen_before_testing=True,created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'SECOND_TIER.json',cfg);clock('stage5_freeze_checkpoint',cells=18)

def build():
 clock('stage5_build_before');start=time.monotonic()
 import dnam961_t2_framecommon as fc,dnam961_t2_namecommon as nc
 builds=[]
 for flavor,cm in [('frame',fc),('name',nc)]:
  for stem in ['engine','independent']:
   src=ROOT/f'scripts/dnam961_t2_{flavor}_{stem}.cpp';out=cm.G/f'{stem}.dylib';subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(out)],check=True);builds.append(dict(source=str(src.relative_to(ROOT)),sha256=sha(src),binary_sha256=sha(out)))
 write(nc.G/'menu_CT.json',nc.namings('CT'));assert len(read(nc.G/'menu_CT.json'))==702
 for name in ['text11.txt','text84.txt','lm27.npy']:
  src=ROOT/'results/framing_variants_20261103/generated/v3'/name
  if not src.exists():src=Path('/Users/vycdev/code/NoitaEyePuzzle')/'results/a27_speed_20261102/generated/v3'/name
  dst=fc.G/'v3'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);builds.append(dict(source=str(src),sha256=sha(src),copy_sha256=sha(dst)))
 write(R/'T2_BUILD.json',dict(files=builds,CT_menu_sha256=sha(nc.G/'menu_CT.json'),scientific_changes='None to950/951 engines/framing/naming/v3; paths/import/accounting relocated. Main942null kernel provides same structural generation with stronger explicit assertions.'))
 charge('stage5_build',time.monotonic()-start);clock('stage5_build_checkpoint')

def search(c,ct,fixed=None,cap=30):
 fixed=fixed or[-1]*6
 if c['backend']=='frame':
  from dnam961_t2_frame_native import Engine,words
  from dnam961_t2_framecommon import V
  e=Engine();v=V[c['variant']];labels,ls=e.labels(ct,c['rule'],v);out=e.search(ct,labels,c['rule'],v,fixed=fixed,cap=cap)
  ds=(C.c_int*9)();e.lib.depth950_get(ds);seg=list(ds)[:len(v['groups'])];bd=[0]*9
  for group,n in zip(v['groups'],seg):
   preceding=0
   for b in group:bd[b]=max(0,min(L[b],n-preceding));preceding+=L[b]
  return dict(seconds=out['seconds']+ls['seconds'],total=out['total'],fulltotal=words(27,labels,[-1]*6),covered=out['stats']['tested'],capped=bool(out['stats']['capped']),hits=out['hits'],entries=[dict(stats=out['stats'],lo=out['lo'],hi=out['hi'],total=out['total'])],production_calls=1,census=[dict(labels=labels,total=out['total'],fulltotal=words(27,labels,[-1]*6))],labels=labels,label_stats=ls,body_depths=bd,segment_depths=seg,depth_histogram=out['depth_histogram'])
 else:
  from dnam961_t2_name_native import Engine
  out=Engine().search(ct,c['rule'],'CT',fixed=fixed,cap=cap);return out

def plant(c,seed,bid):
 rng=random.Random(seed);pt,prov=natural(27,bid,seed)
 if c['backend']=='frame':
  from dnam961_t2_framecommon import V,key
  from dnam961_t2_frame_native import Independent
  k=key(seed+1);v=V[c['variant']];adv=(rng.randrange(2),)*len(v['groups'])if v['offsets']=='common'else tuple(rng.randrange(2)for _ in v['groups'])if v['offsets']=='independent'else(0,)*len(v['groups']);ct=Independent().run(pt,k,c['rule'],v,adv)[0];ans=dict(key=k,advance=list(adv),plaintext=pt,provenance=prov)
 else:
  import dnam961_t2_namecommon as nc
  from dnam961_t2_name_native import Independent
  k=nc.key(seed+1);n=rng.choice(read(nc.G/'menu_CT.json'));ct=Independent().encrypt(pt,k[:6],n['map'],c['rule']);ans=dict(key=k,naming=n,plaintext=pt,provenance=prov)
 return ct,ans

def certify(c,ct,h):
 if c['backend']=='frame':
  from dnam961_t2_framecommon import V
  from dnam961_t2_frame_native import Independent
  from dnam961_t2_frame_model import framed
  assert Independent().run(h['plaintext'],h['key'],c['rule'],V[c['variant']],h['advance'])[0]==ct
  assert framed(h['plaintext'],h['key'],c['rule'],V[c['variant']],h['advance'])[0]==ct
 else:
  from dnam961_t2_name_native import Independent
  assert Independent().encrypt(h['plaintext'],h['word'],h['map'],c['rule'])==ct
  assert Independent().decode(ct,h['word'],h['map'],c['rule'])[0]==h['plaintext']

def work(task):
 c,stage,kind,i,cap=task;name=f'{c["cell"]}_{kind}{i}';ip=G/f't2/{stage}/inputs/{name}.json';op=G/f't2/{stage}/outputs/{name}.json';inp=read(ip);out=search(c,inp['ciphertext'],inp.get('fixed'),cap)
 if c['rule']=='B2':
  from dnam961_t2_v3 import accepted
  for h in out['hits']:h['accepted_v3']=accepted(h['plaintext'])
 write(op,out);return dict(cell=c['cell'],kind=kind,index=i,input=str(ip.relative_to(R)),answer=str((G/f't2/{stage}/answers/{name}.json').relative_to(R)),output=str(op.relative_to(R)),input_sha256=sha(ip),output_sha256=sha(op),seconds=out['seconds'],production_calls=out.get('production_calls',len(out.get('entries',[]))))

def run():
 cfg=read(R/'SECOND_TIER.json');rows=[];reserved=0
 for ci,c in enumerate(cfg['cells']):
  workers=clock('stage5_cell_'+c['cell']);start=time.monotonic();pilot=[]
  if used()+180>=12000:
   rows.append(dict(**c,label='DEFERRED_TO_SLOT',reason='Remaining200machine-minute aggregate budget cannot reserve even pilot+closeout',forecast_seconds=None));write(R/'T2_RESULTS.json',dict(cells=rows,reserved_eye_seconds=reserved));continue
  for i,kind in enumerate(['PLANT','NULL']):
   seed=c['seedbase']+i*100;name=f'{c["cell"]}_{kind}{i}'
   if kind=='PLANT':ct,ans=plant(c,seed,BOOKS[27][0]);fixed=ans['key'][0]
   else:parent=standin(seed,{});ct,cert=structural(parent,seed+1,{});ans=dict(parent=parent,certificate=cert);fixed=random.Random(seed+2).randrange(27)
   write(G/f't2/pilot/inputs/{name}.json',dict(ciphertext=ct,fixed=[fixed]+[-1]*5));write(G/f't2/pilot/answers/{name}.json',ans)
  with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'))as pool:seals=list(pool.map(work,[(c,'pilot',kind,i,30)for i,kind in enumerate(['PLANT','NULL'])]))
  write(R/f'T2_PILOT_SEAL_{c["cell"]}.json',dict(outputs=seals,sealed_before_grade=True));forecasts=[]
  for sr in seals:
   out=read(R/sr['output']);inp=read(R/sr['input']);ans=read(R/sr['answer'])
   for h in out['hits']:certify(c,inp['ciphertext'],h)
   forecast=1.5*out['seconds']*out['fulltotal']/max(1,out['covered'])+2 if out['total']else 1.5*out['seconds']+2;forecasts.append(forecast)
   if sr['kind']=='PLANT'and not out['capped']:
    if c['backend']=='frame':assert any(h['key']==ans['key']and h['advance']==ans['advance']and h['plaintext']==ans['plaintext']for h in out['hits']),'T2_FAILED_CONTROL_PLANT'
    else:assert any(h['word']==ans['key'][:6]and h['map']==ans['naming']['map']and h['plaintext']==ans['plaintext']for h in out['hits']),'T2_FAILED_CONTROL_PLANT'
  forecast=max(forecasts);cap=min(900,max(10,math.ceil(forecast)));charge('stage5_pilot_'+c['cell'],time.monotonic()-start,workers)
  if forecast>900 or used()+reserved+13*cap+120>12000:
   row=dict(**c,label='DEFERRED_TO_SLOT',reason='forecast>15machine minutes'if forecast>900 else'Rolling gate8+Eye5 reservation exceeds remaining aggregate budget',forecast_seconds=forecast,case_cap_seconds=cap);rows.append(row);write(R/'T2_RESULTS.json',dict(cells=rows,reserved_eye_seconds=reserved));clock('stage5_cell_checkpoint_'+c['cell'],label=row['label'],forecast=forecast);continue
  start=time.monotonic();cases=[dict(kind='PLANT'if i<4 else'NULL',index=i,seed=c['seedbase']+1000+i*20,book=BOOKS[27][i]if i<4 else None)for i in range(8)];scientific={str(p.relative_to(ROOT)):sha(p)for p in(ROOT/'scripts').glob('dnam961_t2*')if p.is_file()};gc=dict(**c,cases=cases,case_cap_seconds=cap,forecast_seconds=forecast,scientific_files=scientific,source_sha256=sha(R/'SOURCES_R2.json'),success='950/951 original rule:>=3/4 selected texts>=98% plus certified ciphertext equivalence,unique plaintext exact,all keys reencrypt,all nulls0legalkeys,every search exhaustive;B2frozen946v3 acceptance retained;lexicographic selection',sealed='all8outputs before grade',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
  write(R/f'GATE_CONFIG961_T2_{c["cell"]}.json',gc);(R/f'GATE961_T2_{c["cell"]}.md').write_text('# GATE961_T2 '+c['cell']+'\n\nFrozen before any gate packet.\n\n```json\n'+json.dumps(gc,sort_keys=True,indent=2)+'\n```\n')
  for case in cases:
   i=case['index'];kind=case['kind'];seed=case['seed'];name=f'{c["cell"]}_{kind}{i}'
   if kind=='PLANT':ct,ans=plant(c,seed,case['book'])
   else:parent=standin(seed,{});ct,cert=structural(parent,seed+1,{});ans=dict(parent=parent,certificate=cert)
   write(G/f't2/gate/inputs/{name}.json',dict(ciphertext=ct));write(G/f't2/gate/answers/{name}.json',ans)
  with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'))as pool:seals=list(pool.map(work,[(c,'gate',case['kind'],case['index'],cap)for case in cases]))
  write(R/f'T2_GATE_SEAL_{c["cell"]}.json',dict(outputs=seals,sealed_before_grade=True));rr=[]
  for sr in seals:
   out=read(R/sr['output']);inp=read(R/sr['input']);ans=read(R/sr['answer']);hits=out['hits']
   for h in hits:certify(c,inp['ciphertext'],h)
   accepted=[h for h in hits if h.get('accepted_v3',True)];chosen=min(accepted,key=lambda h:(h.get('parameter',[]),h.get('key',h.get('word')),h.get('advance',[])))if accepted else None;texts={digest(h['plaintext'])for h in hits};r=dict(index=sr['index'],kind=sr['kind'],keys=len(hits),accepted_keys=len(accepted),capped=out['capped'],seconds=out['seconds'],output_sha256=sr['output_sha256'])
   if sr['kind']=='PLANT':
    right=sum(a==b for a,b in zip(sum(chosen['plaintext'],[]),sum(ans['plaintext'],[])))if chosen else 0;r.update(correct=right,exact=right==1027,equivalence_certified=bool(chosen),passed=bool(chosen)and right>=1007 and(len(texts)>1 or right==1027)and not out['capped'])
   else:r['passed']=not hits and not out['capped']
   rr.append(r)
  label='GATE_FAILS'if any(r['capped']for r in rr)else'NULL_ACCEPTS'if any(r['keys']for r in rr if r['kind']=='NULL')else'GATE_PASSES'if sum(r['passed']for r in rr if r['kind']=='PLANT')>=3 else'GATE_FAILS';row=dict(**c,label=label,forecast_seconds=forecast,case_cap_seconds=cap,rows=rr,correct=[r['correct']for r in rr if r['kind']=='PLANT'],null_keys=[r['keys']for r in rr if r['kind']=='NULL']);rows.append(row)
  if label=='GATE_PASSES':reserved+=5*cap
  charge('stage5_gate_'+c['cell'],time.monotonic()-start,workers);write(R/'T2_RESULTS.json',dict(cells=rows,reserved_eye_seconds=reserved));clock('stage5_cell_checkpoint_'+c['cell'],label=label,correct=row['correct'])
 clock('stage5_checkpoint',counts=dict(collections.Counter(r['label']for r in rows)))
if __name__=='__main__':{'freeze':freeze,'build':build,'run':run}[sys.argv[1]]()
