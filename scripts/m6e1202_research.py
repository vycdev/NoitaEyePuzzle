"""Synthetic M1-6 R pilot, frozen branch, and finite solve-time tail."""
from m6e1202_harness import *
from m6e1202_selector import *
from m6e1202_sources import source_packet
# Load pure puzzle grading functions without importing the old output-writing module.
_source=(ROOT/'scripts/rg1199_run.py').read_text()
_nodes=[n for n in ast.parse(_source).body if isinstance(n,ast.FunctionDef)and n.name in {'plant','null','selected_output','grade','null_grade'}]
exec(compile(ast.Module(body=_nodes,type_ignores=[]),'inherited1199_pure_puzzle_grading','exec'),globals())

def summary(o):return {k:o.get(k)for k in('status','seconds','nodes','branches','global_settings','relaxation_survivors','memo_hits','max_depth','solved_horizon','phase_calls','phase_rounds','phase_seconds','naming_branches','external_reason','output','monitor')}

def make_parent(ct,seed,tag):
 ip=G/f'inputs/parent_build_{tag}.json';op=G/f'outputs/parent_built_{tag}.json';write(ip,dict(parent=ct,seed=seed));m=child(['scripts/m6e1202_null.py',ip,op],60,'parent_build_'+tag);assert m['reason']=='EXIT';p=read(op);assert p['status']=='PASS';write(R/f'PARENT_CERT_{tag}1202.json',dict(input=pin(ip),output=pin(op),certificate=p['certificate'],seed_replayed=p['seed_replayed']));return p['ciphertext']

def pilot():
 clock('stage2_start');worker_allowance('stage2');controls=read(R/'CONTROLS1202.json');assert controls['status']in('PASS','C_FAILED_FALLBACK')
 engines=['OLD','PM']+(['C']if controls['C_eligible']else[]);matched=[]
 packets=[ROOT/f'generated/rg1199/inputs/packet_tail_0_{i}.json'for i in range(2)]
 # Only these two declared synthetic packets are opened; old answer files stay sealed.
 pins=[pin(p)for p in packets];cts=[read(p)['ct']for p in packets]
 write(R/'MATCHED_PLAN1202.json',dict(engines=engines,packets=pins,cap_seconds=600,language_order=['EN','FI'],ranking='More completed calls; then more completed outer global settings summed; then larger maximum DFS depth summed; fixed tie OLD,PM,C. CAPPED not a proof or a recovery.',answers_unopened=True))
 for engine in engines:
  clock('stage2a_engine_before',engine=engine)
  oo=batch([(dict(config=config(),ct=ct,engine=engine),600,f'matched_{engine}_{i}')for i,ct in enumerate(cts)])
  for i,o in enumerate(oo):check(o,config(),cts[i]);matched.append(dict(engine=engine,language=['EN','FI'][i],**summary(o)))
  write(R/'MATCHED1202.json',dict(rows=matched,packets=pins));checkpoint('stage2a matched600 '+engine+' EN FI sealed diagnostics')
 def rank(engine):
  rr=[x for x in matched if x['engine']==engine]
  return(sum(x['status']in('SAT','UNSAT')for x in rr),sum(x.get('global_settings')or 0 for x in rr),sum(x.get('max_depth')or 0 for x in rr),-engines.index(engine))
 best=max(engines,key=rank);write(R/'ENGINE_CHOICE1202.json',dict(engine=best,ranks={e:rank(e)for e in engines},rule=read(R/'MATCHED_PLAN1202.json')['ranking']))
 clock('stage2b_start',engine=best)
 res=read(R/'RESERVATIONS1202.json');books={lang:next(x['book']for x in res['books']if x['language']==lang and x['role']=='plant')for lang in('EN','FI')}
 pp=[plant(1202101000+i,6,f'pilot_{i}',lang,books[lang])for i,lang in enumerate(('EN','FI'))];cts=[read(ROOT/p['packet']['path'])['ct']for p in pp]
 nc=make_parent(cts[0],1202101500,'pilot');specs=[(dict(config=config(),ct=ct,engine=best),1800,f'pilot_{i}')for i,ct in enumerate(cts+[nc])]
 write(R/'PILOT_INPUT_SEAL1202.json',dict(plants=pp,null_seed=1202101500,null_builder=pin(ROOT/'scripts/m6e1202_null.py'),null_law='Inherited1199/1196 structural parent null, opening/copy/border/histogram preservation; not simple tail shuffle.',engine=best,cap_seconds=1800))
 oo=[];workers=worker_allowance('pilot_wave')
 for j in range(0,3,workers):
  oo.extend(batch(specs[j:j+workers]));write(R/f'PILOT_OUTPUT_SEAL_{j}1202.json',dict(outputs=oo,answers_unopened=True))
 write(R/'PILOT_OUTPUT_SEAL1202.json',dict(outputs=oo,all_sealed_before_answers=True))
 pg=[grade(o,read(ROOT/p['answer']['path']),f'pilot_{i}')for i,(o,p)in enumerate(zip(oo[:2],pp))];ng=null_grade(oo[2],config(),nc,'pilot_null');powered=all(x['status']=='SAT'and x['after']>=1007 for x in pg);nr=oo[2]['status']=='UNSAT';cap=3600 if any(x['status']=='SAT'and x['seconds']>1200 for x in pg)else 1800
 write(R/'PILOT1202.json',dict(engine=best,matched=matched,plants=pg,null=ng,POWERED1202=powered,NULL_RESOLVES1202=nr,frozen_cap=cap,rows=[summary(o)for o in oo],all_outputs_sealed_before_answers=True))
 freeze_base=dict(host=6,rung='R',model=config(),engine=best,cap_seconds=cap,binary=pin(G/('m6e1202_'+best.lower())),engine_sources=[pin(ROOT/f'scripts/m6e1202_{n}.cpp')for n in('afhost',best.lower())],decoder_code=[pin(ROOT/f'scripts/m6e1202_{n}.py')for n in('common','model','driver','harness','limit','selector','readability','null','sources')],selector=pin(R/'SELECTOR1202.json'),selector_tables=[pin(G/f'selector_{lang}.npy')for lang in('EN','FI')],readability_rule_sha256=RULE,reservations=pin(R/'RESERVATIONS1202.json'),sources=pin(R/'SOURCES1202.json'),pilot=pin(R/'PILOT1202.json'),gate=dict(plant_seeds=list(range(1202400000,1202400004)),languages=['EN','EN','FI','FI'],books=[x['book']for lang in('EN','FI')for x in res['books']if x['language']==lang and x['role']=='plant'],null_seeds=list(range(1202450000,1202450004)),null_law='OWNER_GATE1199: first49 held, each body tail independently shuffled; exact full histogram.',success_rule='>=3/4 plants recover>=1007/1027 after S1199; all differences certified by legal planted and returned full9body re-encryption. Every null has no A27v3 readable selected text. Capped plants fail; capped no-output nulls satisfy no-readable but not UNSAT. Seal all8 outputs before answers.',separation='Procedural separate files under one executor; no OS-enforced blinding.'),Eye_route=dict(packet_source=read(R/'PINS1202.json')['packet_source_metadata'],expected_sha256=SHA,order=NAMES,lengths=L,parent_seeds=list(range(1202300000,1202300004)),parent_builder=pin(ROOT/'scripts/m6e1202_null.py'),parent_native=pin(G/'independent.dylib'),one_Eye_call=True),Eye_bytes_read=False)
 write(R/'DECODER_FREEZE1202.json',freeze_base);write(R/'GATE_FREEZE1202.json',freeze_base);clock('stage2_complete',POWERED1202=powered,NULL_RESOLVES1202=nr);checkpoint('stage2 R power pilot and DECODER_FREEZE1202 GATE_FREEZE1202')

if __name__=='__main__':{'pilot':pilot}[sys.argv[1]]()
