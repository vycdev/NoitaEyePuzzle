"""Prospective pilot and owner gate; outputs sealed before answer grading."""
from ic1219_controls import *
from ic1219_readability import score,prepare
from ic1219_stat import geometry
_,FORKS,_=geometry()
COPIES=[(i,54+3*i,j,54+3*j,34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
def fork(i,j):return FORKS[min(i,j),max(i,j)]
defs(ROOT/'scripts/sk1205_stage1.py',{'structural_null'},globals())
def plant(d,lang,seed,role,j,tag):
 bb=[x['book']for x in read(R/'SOURCES1219.json')['books']if x['language']==lang and x['role']==role];book=bb[j%len(bb)];pt,prov=source_packet(lang,seed,book=book);k,s=draw(seed+500000,d);ct=encode(d,k,s,pt);assert replay(d,k,s,pt)==ct and ties_hold(pt,SK)
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';write(ap,dict(host=d,key=k,sigma=s,plaintext=pt,ciphertext=ct,provenance=prov,language=lang,seed=seed,book=book));write(ip,dict(host=d,ct=ct,ties=SK));return dict(answer=pin(ap),packet=pin(ip),seed=seed,book=book,language=lang),ct

def pilots():
 clock('stage3_pilots');ds=read(R/'ISOCOPY1219.json')['hosts'];wanted=read(R/'ROOT1219.json')['retained'];controlled=[d for d in ds if d['name']in wanted and read(R/('CONTROLS1219_'+d['name']+'.json'))['status']=='PASS'];prepare()
 freeze=dict(name='PILOT_FREEZE1219',utc=utc(),hybrids=[d['name']for d in controlled],hosts=pin(R/'ISOCOPY1219.json'),solver=pin(ROOT/'scripts/ic1219_solver.cpp'),binary=pin(G/'solver'),serializer=pin(ROOT/'scripts/ic1219_engine.py'),controls=[pin(R/('CONTROLS1219_'+d['name']+'.json'))for d in controlled],source=pin(R/'SOURCES1219.json'),readability=pin(R/'READABILITY1219.json'),skeleton=pin(ROOT/'results/skelr_1205_20261108/SKELETON1205.json'),plant_seeds=[1219400000+j*1000+i for j in range(len(ds))for i in range(2)],null_seeds=[1219450000+j for j in range(len(ds))],cap_seconds=1800,selection='First exact SAT in orientation order0..15, chronological plaintext letters0..26; no language model or planted source enters search.',success='Both fresh EN/FIplants exactly1027/1027 with exact complete-key reencryptions, and null completeUNSAT. No owner gate credit.',not_after=read(R/'STAGE3_START1219.json')['not_after'],no_pilot_plants_generated=True)
 dump('PILOT_FREEZE1219',freeze);checkpoint('stage3 push pilot freeze after S2 atlas controls')
 assert subprocess.check_output(['git','show','origin/main:results/isocopy_1219_20261109/PILOT_FREEZE1219.json'])==(R/'PILOT_FREEZE1219.json').read_bytes()
 entries=[];cases={};nulls={}
 for j,d in enumerate(ds):
  if d not in controlled:continue
  pp=[]
  for i,lang in enumerate(('EN','FI')):
   tag=f'pilot_{d["name"]}_{lang}';p,ct=plant(d,lang,1219400000+j*1000+i,'pilot',0,tag);pp.append(p);entries.append((tag,dict(host=d,ct=ct,ties=SK),1800))
   if i==0:nu,cert=structural_null(ct,1219450000+j);nulls[d['name']]=dict(ct=nu,certificate=cert)
  tag=f'pilot_{d["name"]}_null';entries.append((tag,dict(host=d,ct=nulls[d['name']]['ct'],ties=SK),1800));cases[d['name']]=pp
 dump('PILOT_INPUT1219',dict(cases=cases,nulls={k:v['certificate']for k,v in nulls.items()}));oo=wave(entries,'pilots',dt.datetime.fromisoformat(freeze['not_after']));dump('PILOT_OUTPUT_SEAL1219',dict(utc=utc(),all_outputs_before_answers=True,outputs=[pin(G/f'outputs/{tag}.json')for tag in oo if(G/f'outputs/{tag}.json').exists()]))
 rows=[]
 for d in controlled:
  gg=[]
  for lang,p in zip(('EN','FI'),cases[d['name']]):
   o=oo[f'pilot_{d["name"]}_{lang}'];gg.append(grade(o,d,read(ROOT/p['answer']['path']),1800))
  no=oo[f'pilot_{d["name"]}_null'];nr=dict(status=no['status'],seconds=no['seconds'],readable=False,certificate=nulls[d['name']]['certificate'])
  if no['status']=='SAT':verify(no,d,nulls[d['name']]['ct'],SK);nr['features']=score(no['plaintext']);nr['readable']=bool(nr['features']['accepted_v3'])
  status='POWERED'if all(g['status']=='SAT' and g['correct']==1027 for g in gg) and no['status']=='UNSAT' else'UNPOWERED';rows.append(dict(name=d['name'],status=status,plants=gg,null=nr));print('PILOT',d['name'],status,gg,nr['status'],flush=True)
 dump('PILOTS1219',dict(utc=utc(),rows=rows,owner_gate_credit=False));checkpoint('stage3 fresh bilingual1800s pilots sealed and graded')

def gates():
 clock('stage4_gate');ds=read(R/'ISOCOPY1219.json')['hosts'];powered=[r for r in read(R/'PILOTS1219.json')['rows']if r['status']=='POWERED'];rows=[]
 for pilot in powered:
  d=next(d for d in ds if d['name']==pilot['name']);cap=8*max(g['seconds']for g in pilot['plants']);j=ds.index(d)
  if(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<4*(cap+2)+1500:
   rows.append(dict(name=d['name'],status='NOT_RUN_TIME_LIMIT',cap_seconds=cap,reason='Eight full equal-cap gate calls in four two-worker waves plus25min closeout cannot fit.'));continue
  gf=dict(name='GATE_FREEZE1219_'+d['name'],utc=utc(),host=d,hybrids=pin(R/'ISOCOPY1219.json'),pilot=pin(R/'PILOTS1219.json'),decoder=pin(R/'PILOT_FREEZE1219.json'),binary=pin(G/'solver'),independent_code=pin(ROOT/'scripts/ic1219_models.py'),serializer=pin(ROOT/'scripts/ic1219_engine.py'),cap_seconds=cap,languages=['EN','EN','FI','FI'],plant_seeds=[1219500000+j*1000+i for i in range(4)],null_seeds=[1219550000+j*1000+i for i in range(4)],source=pin(R/'SOURCES1219.json'),rule='>=3/4plants at least1007/1027; every residual certified by selected and planted complete legal reencryptions. Unique plaintexts require exact. Every null completeUNSAT and no readable output under frozenA27v3. All8outputs sealed before answers. Caps fail plants and are UNKNOWN for exclusion.',no_gate_plants_generated=True)
  dump('GATE_FREEZE1219_'+d['name'],gf);checkpoint('stage4 push4plus4 owner gate freeze '+d['name']);assert subprocess.check_output(['git','show','origin/main:'+str((R/('GATE_FREEZE1219_'+d['name']+'.json')).relative_to(ROOT))])==(R/('GATE_FREEZE1219_'+d['name']+'.json')).read_bytes()
  entries=[];pp=[];nullcts=[];certs=[]
  for i,lang in enumerate(gf['languages']):
   tag=f'gate_{d["name"]}_{i}';p,ct=plant(d,lang,gf['plant_seeds'][i],'gate',i,tag);pp.append(p);nu,cert=structural_null(ct,gf['null_seeds'][i]);nullcts.append(nu);certs.append(cert);entries.extend([(tag,dict(host=d,ct=ct,ties=SK),cap),(tag+'_null',dict(host=d,ct=nu,ties=SK),cap)])
  dump('GATE_INPUT1219_'+d['name'],dict(packets=pp,null_certificates=certs));oo=wave(entries,'gate_'+d['name']);dump('GATE_OUTPUT_SEAL1219_'+d['name'],dict(utc=utc(),all8_outputs_before_answers=True,outputs=[pin(G/f'outputs/{tag}.json')for tag in oo]))
  gg=[];nn=[]
  for i,p in enumerate(pp):
   gg.append(grade(oo[f'gate_{d["name"]}_{i}'],d,read(ROOT/p['answer']['path']),cap));no=oo[f'gate_{d["name"]}_{i}_null'];nr=dict(status=no['status'],seconds=no['seconds'],readable=False)
   if no['status']=='SAT':verify(no,d,nullcts[i],SK);nr['features']=score(no['plaintext']);nr['readable']=bool(nr['features']['accepted_v3'])
   nn.append(nr)
  passed=sum(g['success']for g in gg)>=3 and all(n['status']=='UNSAT'and not n['readable']for n in nn);rr=dict(name=d['name'],status='PASS'if passed else'FAIL',plants=gg,nulls=nn,cap_seconds=cap,owner_gate_credit=passed);rows.append(rr);dump('GATE1219_'+d['name'],rr);print('GATE',d['name'],rr['status'],gg,nn,flush=True);checkpoint('stage4 owner gate '+d['name']+' '+rr['status'])
 dump('GATES1219',dict(rows=rows,utc=utc()));checkpoint('stage4 gates complete')
if __name__=='__main__':{'pilots':pilots,'gates':gates}[sys.argv[1]]()
