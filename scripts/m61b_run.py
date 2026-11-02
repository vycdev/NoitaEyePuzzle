"""Step943 synthetic pins, literal controls, cost, sealed pilots and gates."""
from m61b_common import *
from m61b_models import *
from m61b_search import build_tables,solve,compare
from m61b_source import fetch
from m61b_frame import map_packet
from m61b_nulls import null904
import subprocess,shutil
OLD=ROOT/'results/marathon61_20261102'
PILOT_BOOKS=[345,1260];GATE_BOOKS=[2701,2591,768,2600]
def stage0():
 checkpoint('stage0_before_pins');start=time.monotonic()
 files=['results/marathon61_20261102/PROPOSALS_FREEZE.json','scripts/m61_models.py','results/marathon61_20261102/CONTROLS.json','results/m60_eye_run_20261102/EQUIVALENCE.json','results/m60_eye_run_20261102/EYE_RUN_M60B.md','results/marathon60_20261102/GATE_M60_A27.md','results/small_key_longjob_20261102/READABILITY_V3.md','scripts/m61_legacy_readability.py']
 files+=list(read(OLD/'PINS.json')['files'])
 files+=['results/m60_eye_run_20261102/EYE_'+m+'_RESULT.json' for m in ['E1','E5','E3','E4','E2','N3','N7','N2','N6','N1']]
 pins={p:sha(ROOT/p) for p in sorted(set(files))};assert pins['scripts/m61_models.py']==read(OLD/'PROPOSALS_FREEZE.json')['models_sha256'];assert pins['results/small_key_longjob_20261102/READABILITY_V3.md']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 assert (ROOT/'scripts/m61b_models.py').read_text()==(ROOT/'scripts/m61_models.py').read_text().replace('from m61_common import *','from m61b_common import *')
 write(R/'PINS.json',dict(head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=pins,model_copy_only_common_import_redirected=True,no_eye_access=True))
 for bid in [11,84,46,74,76,1661]:
  p=OLD/'generated/books'/f'text{bid}.txt'
  if p.exists():shutil.copyfile(p,G/'books'/p.name)
  else:fetch(bid)
 shutil.copyfile(OLD/'generated/lm27.npy',G/'lm27.npy')
 rows=[]
 for mi,m in enumerate(SIZES):
  expected=read(OLD/'CONTROLS.json')['rows'][mi];assert expected['model']==m
  for j in range(6):
   rng=random.Random(940180000+100*mi+j);key=draw_key(m,rng);pt=[[rng.randrange(27) for _ in range(100)] for _ in range(2)] if j<5 else map_packet([46,74,76,1661][mi%4],940181000+mi)['plaintext'];ct=encode(m,key,pt);old=expected['known_key_controls'][j]
   assert key==old['key'] and digest(pt)==old['plaintext_sha256'] and digest(ct)==old['ciphertext_sha256'] and inverse(m,key,ct)==pt
   rows.append(dict(model=m,index=j,plaintext_sha256=digest(pt),ciphertext_sha256=digest(ct),exact=True))
 write(R/'CONTROL_REPLAY.json',dict(label='PASS',packets=60,rows=rows));charge('stage0_replay',time.monotonic()-start);checkpoint('stage0_complete',controls=60)
def build():
 checkpoint('stage1_before_build');start=time.monotonic()
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m61b_native.cpp'),'-o',str(G/'census943.dylib')],check=True,timeout=60)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m61_null_kernel.cpp'),str(ROOT/'scripts/m61_null_detect.cpp'),'-o',str(G/'null904.dylib')],check=True,timeout=60)
 build_tables();charge('stage1_build',time.monotonic()-start);checkpoint('stage1_build_complete')
 rows=[fetch(b) for b in [1342]+PILOT_BOOKS+GATE_BOOKS];write(R/'SOURCES.json',dict(rows=rows,disjoint_from_934_938_940=True,excluded_books=[120,514,64317,67138,67969,68449,35,36,43,55,46,74,76,1661]))
def freeze(kind,m,mi):
 count=2 if kind=='PILOT' else 4;base=943000000 if kind=='PILOT' else 943200000
 fr=dict(model=m,kind=kind,count=count,books=PILOT_BOOKS if kind=='PILOT' else GATE_BOOKS,source_seed=base+100*mi,key_seed=base+10000+100*mi,null_seed=base+20000+100*mi,seconds=120,cap=10000,domain=SIZES[m]*27*6806,ranking='Unchanged917 A27 v3 then904 T-only descending, full numeric key ascending',source_frame='934 maximum-five18-pair map windows,36 exact forks',null='Unchanged904/759; blocked/identity stops without replacement',success='PILOT both; GATE at least3/4 >=98% plus legal equivalence residuals and exact full re-encryption; unique plaintext exact; all nulls empty; caps fail',before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pins={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('m61b_*'))},binaries={p.name:sha(p) for p in G.glob('*.dylib')},lm_sha256=sha(G/'lm27.npy'),sources_sha256=sha(R/'SOURCES.json'))
 if kind=='GATE':
  doc=f'# GATE_M61_{m}, step943 binding\n\nModel {m}; exact frozen940 equations and literal domain {fr["domain"]}. Public books {fr["books"]}; source/key/null base seeds {fr["source_seed"]}/{fr["key_seed"]}/{fr["null_seed"]} plus i=0..3. All template model/reset, books/seeds and budget bindings are superseded by these: M61 initial affine deck and keyed governor reset per body, one worker,75 machine minutes total,3.5h awake from21:29:25UTC. Same solver, unchanged A27v3/T-only,120s/call,10000 capacity,18 pairs/36 forks,98%+proven equivalence, independent full recount, globally sealed outputs. No Eye access before Stage3 committed and pushed.\n\n'+(ROOT/'results/marathon60_20261102/GATE_M60_A27.md').read_text()
  (R/f'GATE_M61_{m}.md').write_text(doc);fr['gate_document_sha256']=sha(R/f'GATE_M61_{m}.md')
 write(R/f'{kind}_{m}_FREEZE.json',fr);return fr
def generate(fr):
 m=fr['model'];kind=fr['kind'];manifest=[];parents=[];certs=[]
 for i,bid in enumerate(fr['books']):
  src=map_packet(bid,fr['source_seed']+i);key=draw_key(m,random.Random(fr['key_seed']+i));ct=encode(m,key,src['plaintext']);assert inverse(m,key,ct)==src['plaintext'];validate_framing(ct)
  for b,s,c,t,n in src['pairs']:assert src['plaintext'][b][s:s+n]==src['plaintext'][c][t:t+n]
  label=f'{kind}_{m}_{i}';null,cert=null904(ct,fr['null_seed']+i);assert null is not None,('NULL_BUILD_BLOCKED',m,i,cert);cert.update(label=label,certified_before_search=True);certs.append(cert)
  write(G/'answers'/f'{label}.json',dict(key=key,**src))
  for k,c in [('PLANT',ct),('NULL',null)]:
   name=label+'_'+k;path=G/'inputs'/f'{name}.json';write(path,dict(model=m,ciphertext=c));manifest.append(dict(label=name,sha256=sha(path)))
  parents.append(dict(label=label,book=bid,source_seed=fr['source_seed']+i,key_seed=fr['key_seed']+i,source_pairs_checked=18,opening_forks_checked=36,answer_sha256=sha(G/'answers'/f'{label}.json')))
 write(R/f'{kind}_{m}_INPUT_COMMITMENT.json',dict(inputs=manifest,parents=parents,before_search=True));write(R/f'{kind}_{m}_NULL_CERTIFICATES.json',dict(rows=certs));return manifest
def seal_calls(kind,m,manifest):
 rows=[]
 for row in manifest:
  checkpoint(kind+'_before_call',label=row['label']);ip=G/'inputs'/f'{row["label"]}.json';assert sha(ip)==row['sha256'];out=solve(read(ip));op=G/'outputs'/f'{row["label"]}.json';write(op,out);rows.append(dict(label=row['label'],sha256=sha(op),status=out['status']))
 write(R/f'{kind}_{m}_OUTPUT_SEAL.json',dict(rows=rows,before_answer_reveal=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
def grade(kind,m):
 seal=read(R/f'{kind}_{m}_OUTPUT_SEAL.json');fr=read(R/f'{kind}_{m}_FREEZE.json');checks=[]
 for row in seal['rows']:
  op=G/'outputs'/f'{row["label"]}.json';assert sha(op)==row['sha256'];packet=read(G/'inputs'/op.name);out=read(op)
  if out['status']=='EXHAUSTIVE':checks.append(dict(input_label=row['label'],**compare(packet,out)))
 rows=[];equivs=[]
 for i in range(fr['count']):
  label=f'{kind}_{m}_{i}';a=read(G/'answers'/f'{label}.json');out=read(G/'outputs'/f'{label}_PLANT.json');null=read(G/'outputs'/f'{label}_NULL.json');c=out['candidates'][out['selected']] if out['selected'] is not None else None
  correct=sum(x==y for b,z in zip(a['plaintext'],c['plaintext']) for x,y in zip(b,z)) if c else 0;ct=read(G/'inputs'/f'{label}_PLANT.json')['ciphertext'];eq=bool(c and encode(m,c['key'],c['plaintext'])==ct and encode(m,a['key'],a['plaintext'])==ct)
  residual=[[b,t,x,y] for b,(u,v) in enumerate(zip(a['plaintext'],c['plaintext'])) for t,(x,y) in enumerate(zip(u,v)) if x!=y] if c else []
  equivs.append(dict(index=i,planted_key=a['key'],selected_key=c['key'] if c else None,residual=residual,both_legal_full_reencrypt=eq,nontrivial_class_proven=bool(residual and eq)))
  rows.append(dict(index=i,correct=correct,legal=out['stats']['legal'],admitted=len(out['accepted_indices']),null_legal=null['stats']['legal'],null_admitted=len(null['accepted_indices']),qualifies=correct>=math.ceil(.98*1027) and eq and out['status']=='EXHAUSTIVE',cap=out['status']!='EXHAUSTIVE' or null['status']!='EXHAUSTIVE'))
 passes=sum(r['qualifies'] for r in rows);ok=passes>=(2 if kind=='PILOT' else 3) and not any(r['null_admitted'] or r['cap'] for r in rows)
 result=dict(model=m,label=('PILOT_RECOVERS' if ok else 'PILOT_FAILS') if kind=='PILOT' else ('GATE_PASSES' if ok else 'GATE_FAILS'),correct=[r['correct'] for r in rows],qualifying=passes,rows=rows,recount_pass=True)
 write(R/f'{kind}_{m}_RECOUNT.json',dict(rows=checks));write(R/f'{kind}_{m}_EQUIVALENCE.json',dict(rows=equivs));write(R/f'{kind}_{m}_RESULT.json',result);return result
def pilots():
 checkpoint('stage1_before_cost_and_pilots');costs=read(R/'COST.json')['rows'] if (R/'COST.json').exists() else [];results=[]
 for mi,m in enumerate(SIZES):
  if (R/f'PILOT_{m}_OUTPUT_SEAL.json').exists():
   result=grade('PILOT',m);results.append(result);write(R/'PILOT_RESULTS.json',dict(rows=results));checkpoint('stage1_model_complete_resumed',model=m,label=result['label'],correct=result['correct']);continue
  checkpoint('stage1_before_cost',model=m);src=map_packet(1342,943080000+mi);key=draw_key(m,random.Random(943090000+mi));packet=dict(model=m,ciphertext=encode(m,key,src['plaintext']));write(G/'controls'/f'COST_{m}.json',packet);out=solve(packet);write(G/'controls'/f'COST_{m}_OUTPUT.json',out)
  cost=dict(model=m,domain=SIZES[m]*27*6806,seconds=out['seconds'],status=out['status'],label='COST_READY' if out['status']=='EXHAUSTIVE' and out['seconds']<=120 else 'TOO_BIG');costs.append(cost);write(R/'COST.json',dict(rows=costs))
  if cost['label']=='TOO_BIG':results.append(dict(model=m,label='TOO_BIG'));continue
  compare(packet,out);fr=freeze('PILOT',m,mi);manifest=generate(fr);seal_calls('PILOT',m,manifest);result=grade('PILOT',m);results.append(result);write(R/'PILOT_RESULTS.json',dict(rows=results));checkpoint('stage1_model_complete',model=m,label=result['label'],correct=result['correct'])
 write(R/'PILOT_RESULTS.json',dict(rows=results));checkpoint('stage1_complete')
def equivalence():
 checkpoint('stage2_before_equivalence');models=[r['model'] for r in read(R/'PILOT_RESULTS.json')['rows'] if r['label']=='PILOT_RECOVERS'];pairs=[]
 # A full-domain zero-preimage counterexample suffices for each unordered pair.
 for i,m in enumerate(models):
  for other in models[i+1:]:
   witnesses=[]
   for src,dst in [(m,other),(other,m)]:
    packet=read(G/'inputs'/f'PILOT_{src}_0_PLANT.json');packet['model']=dst;out=solve(packet);r=compare(packet,out);witnesses.append(dict(source=src,target=dst,legal=out['stats']['legal'],ciphertext_sha256=digest(packet['ciphertext']),independent_recount=True))
    if out['stats']['legal']==0:break
   assert any(w['legal']==0 for w in witnesses),('INEQUIVALENCE_UNPROVEN',m,other)
   pairs.append(dict(models=[m,other],label='PROVABLY_NOT_CIPHERTEXT_EQUIVALENT',witnesses=witnesses));write(R/'EQUIVALENCE.json',dict(models=models,pairs=pairs))
 write(R/'EQUIVALENCE.json',dict(models=models,pairs=pairs,proof='Legal synthetic ciphertext in one emitter class has zero preimages over entire finite domain of the other.'))
 checkpoint('stage2_equivalence_complete',pairs=len(pairs))
def gates():
 checkpoint('stage2_before_gates');todo=[r['model'] for r in read(R/'PILOT_RESULTS.json')['rows'] if r['label']=='PILOT_RECOVERS'];manifests={}
 for m in todo:
  fr=freeze('GATE',m,list(SIZES).index(m));manifest=generate(fr);manifests[m]=manifest;seal_calls('GATE',m,manifest);checkpoint('stage2_model_sealed',model=m)
 write(R/'ALL_GATE_OUTPUTS_SEAL.json',dict(models=todo,seals={m:sha(R/f'GATE_{m}_OUTPUT_SEAL.json') for m in todo},before_any_gate_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 results=[]
 for m in todo:
  result=grade('GATE',m);results.append(result);write(R/'GATE_RESULTS.json',dict(rows=results));checkpoint('stage2_model_complete',model=m,label=result['label'],correct=result['correct'])
 write(R/'GATE_RESULTS.json',dict(rows=results));checkpoint('stage2_complete')
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['stage0','build','pilots','equivalence','gates']);a=p.parse_args();globals()[a.stage]()
