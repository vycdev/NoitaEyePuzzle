from cx1142_sources import *
def freeze(stage='power'):
 clock('stage2_freeze_before' if stage=='power' else 'stage3_freeze_before')
 assert read(R/'CONTROLS1142.json')['status']=='PASS' and read(R/'COUNTCRIB1142.json')['status']=='PASS'
 seedbase=1142100000 if stage=='power' else 1142400000;nullbase=1142150000 if stage=='power' else 1142450000
 p=R/('PILOT_FREEZE1142.json' if stage=='power' else 'GATE_FREEZE1142.json')
 write(p,dict(status='FROZEN_BEFORE_GENERATION',kind='opening-crib supplied-text gate' if stage=='gate' else 'software power',plant_seeds=list(range(seedbase,seedbase+4)),null_seeds=list(range(nullbase,nullbase+4)),models='Alternating STABLE_EXTRACT and first committed admitted1135DECK, k=case%4 forM93,0forDECK.',source_law='First four fresh qualified reserved English prose books for power; next four for gate. Exact frozen real-menu headers (seeded index) plus sampled verbatim A27 prose tails;10000source-only framing/no-double draws perbody; no output-based selection. Uniform naming drawn once after source.',source_rule=pin(ROOT/'scripts/cx1142_sources.py'),decoder=pin(ROOT/'scripts/cx1142_native.cpp'),adapter=pin(ROOT/'scripts/cx1142_engine.py'),inventory=pin(R/'DETERMINISM1142.json'),menu=pin(R/'MENUS1142.json'),budget=dict(nodes=200000,seconds=20,max_outputs=64),selection='Among the first64native DFS completions select highest pinnedSELECTOR1076score; deterministic plaintext/key tie-break. CAPPED outputs are recorded but receive no recovery credit. Selections seal and push before answer files are graded.',rungs=[52,151],wrong_cribs='First512frozen decoy entries, no output selection, all four plants, bothrungs.',success='Every true crib legal; at least3/4>=98%correct with every residual certified by exact fullciphertext reencryption under a legal naming; recovered key reencryption allmessages; >=99%wrongcribs EMPTY and all four matchednull fulldecoder calls EMPTY at151. Models with unique plaintext require exact recovery. A null passing A27v3fails readable criterion regardless of crib legality. Capped/incomplete outputs fail.',owner_rule=read(R/'PINS1142.json')['owner_rule'],null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),Eye_reads=0))
 protocol=read(p);protocol['binary']=pin(G/'native');protocol['runtime']=[pin(ROOT/'scripts'/name) for name in ['cx1142_common.py','cx1142_models.py','cx1142_engine.py','cx1142_sources.py','cx1142_language.py','cx1142_pilot.py','m93_1126_models.py','cy1135_grammar.py','m95_1137_models.py','m94_1131_models.py','m94_1131_round2_models.py','cf1132_language.py','m74g_1014_v3.py']];write(p,protocol)
 checkpoint('freeze '+stage+' four fresh prose plants nulls decoder caps and success rule')
def generate(stage):
 f=read(R/('PILOT_FREEZE1142.json' if stage=='power' else 'GATE_FREEZE1142.json'));pushed(R/('PILOT_FREEZE1142.json' if stage=='power' else 'GATE_FREEZE1142.json'));ds=read(R/'DETERMINISM1142.json')['designs'];menu={kind:read(G/f'menus/{kind}.json') for kind in ['real','decoy']};books=fetch_sources(4 if stage=='power' else 8);prepare_nulls();inputs=[];answers=[]
 for i,seed in enumerate(f['plant_seeds']):
  ans=make_plant(i,seed,books[i+(0 if stage=='power' else 4)],ds,menu);ap=G/f'answers/{stage}_{i}.json';write(ap,ans);answers.append(pin(ap));inp={k:ans[k] for k in ['seed','case','design','mechanical','entry_index','crib','ciphertext']};p=G/f'inputs/{stage}_{i}.json';write(p,inp);inputs.append(pin(p))
  child,cert=strict_null(ans['ciphertext'],f['null_seeds'][i]);p=G/f'inputs/{stage}_null{i}.json';write(p,dict(**{k:v for k,v in inp.items() if k!='ciphertext'},ciphertext=child,certificate=cert));inputs.append(pin(p))
 write(R/f'{stage.upper()}_INPUT_SEAL1142.json',dict(inputs=inputs,answers=answers,selection_blinding='Procedural within one executor, separate input/answer files; no independent evaluator or OS isolation claim.',Eye_reads=0));clock(stage+'_inputs_generated');checkpoint(stage+' four fresh plants four strict nulls sealed')
def solve(stage):
 from cx1142_language import score,features
 f=read(R/('PILOT_FREEZE1142.json' if stage=='power' else 'GATE_FREEZE1142.json'));menu=read(G/'menus/decoy.json');rows=[]
 for p in [f['binary'],*f['runtime']]:assert sha(ROOT/p['path'])==p['sha256'],'FROZEN_RUNTIME'
 for i in range(4):
  for null in [False,True]:
   inp=read(G/f'inputs/{stage}_{"null" if null else ""}{i}.json');m=Machine(inp['design'],inp['mechanical'])
   for rung in [52,151]:
    clock(stage+'_solve_before',case=i,null=null,rung=rung);crib=[r[:h] for r,h in zip(inp['crib'],SHAPES[rung])];rr,receipt=call('SOLVE',m,ct=inp['ciphertext'],crib=crib,label=f'{stage}_{i}_{null}_{rung}',**dict(cap=f['budget']['nodes'],seconds=f['budget']['seconds'],maxout=f['budget']['max_outputs']))
    selected=None
    if rr['outputs']:
     candidates=[]
     for o in rr['outputs']:
      sc=score(o['plaintext']);feat=features(o['plaintext']);candidates.append(((-sc,sum(o['plaintext'],[]),o['naming']),dict(**o,score=sc,features=feat)))
     selected=min(candidates,key=lambda x:x[0])[1]
    outpath=G/f'outputs/{stage}_{i}_{null}_{rung}.json';write(outpath,dict(result=rr,selected=selected));row=dict(case=i,null=null,rung=rung,status=rr['status'],nodes=rr['nodes'],solutions=rr['solutions'],seconds=rr['seconds'],output=pin(outpath),receipt=receipt)
    if not null:
     wrong=[[r[:h] for r,h in zip(e['crib'],SHAPES[rung])] for e in menu[:512]];w,rec=call('SCAN',m,ct=inp['ciphertext'],pt=wrong,label=f'{stage}_wrong_{i}_{rung}');row.update(wrong_cribs=512,wrong_legal=len(w['legal']),true_crib_legal=partial(m.origins(crib),inp['ciphertext']) is not None)
    rows.append(row)
 write(R/f'{stage.upper()}_OUTPUT_SEAL1142.json',dict(rows=rows,source_answers_opened_by_solver=False,selector='Pinned1076; first64DFScompleted candidates only; cappedoutputs no credit.'));clock(stage+'_outputs_sealed');checkpoint(stage+' all outputs and choices sealed before grading')
def grade(stage):
 sealpath=R/f'{stage.upper()}_OUTPUT_SEAL1142.json';pushed(sealpath);seal=read(sealpath);rows=[]
 for row in seal['rows']:
  o=read(ROOT/row['output']['path']);selected=o['selected'];new=dict(row,readable=bool(selected and selected['features']['accepted_v3']))
  if not row['null']:
   ans=read(G/f'answers/{stage}_{row["case"]}.json');pt=None if selected is None else selected['plaintext'];correct=0 if pt is None else sum(a==b for x,y in zip(pt,ans['plaintext']) for a,b in zip(x,y));cert=bool(selected and literal_verify(Machine(ans['design'],ans['mechanical']),pt,selected['naming'],ans['ciphertext'])==1027)
   new.update(correct=correct,total=1027,exact=correct==1027,equivalent=cert,passed=correct>=math.ceil(.98*1027) and cert and row['status']!='CAPPED',residual_positions=[] if pt is None else [[b,t] for b,(x,y) in enumerate(zip(pt,ans['plaintext'])) for t,(a,c) in enumerate(zip(x,y)) if a!=c])
  rows.append(new)
 target=[r for r in rows if r['rung']==151];plants=[r for r in target if not r['null']];nulls=[r for r in target if r['null']];power=all(r['true_crib_legal'] for r in plants) and sum(r['passed'] for r in plants)>=3 and sum(r['wrong_legal'] for r in plants)<=.01*2048 and all(r['status']=='EMPTY' for r in nulls)
 result=dict(status='POWERED' if power else 'WALL',passed=power,rows=rows,plant_passes=sum(r['passed'] for r in plants),null_empty=sum(r['status']=='EMPTY' for r in nulls),wrong_legal=sum(r['wrong_legal'] for r in plants),wrong_trials=2048,gate_kind='opening crib supplied; not unknown-plaintext recovery',owner_rule=read(R/'PINS1142.json')['owner_rule'])
 write(R/('POWER1142.json' if stage=='power' else 'GATE1142.json'),result)
 if not power:write(R/'WALL1142.json',dict(stage=stage,measured_blocker=result,disposition='Proceed to Stage4 only as exact exclusion screen; no Eye postcrib decode and legalentries are leads only.'))
 clock(stage+'_graded',passed=power,plant_passes=result['plant_passes'],null_empty=result['null_empty']);checkpoint(stage+' graded fresh recovery results and stage disposition')
if __name__=='__main__':
 action=sys.argv[1];stage=sys.argv[2] if len(sys.argv)>2 else 'power';dict(freeze=freeze,generate=generate,solve=solve,grade=grade)[action](stage)
