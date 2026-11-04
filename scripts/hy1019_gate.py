import sys;sys.dont_write_bytecode=True
from hy1019_develop import *
from hy1019_certificate import certificate,passes

def freeze():
 clock('stage1_final_freeze_begin');d=read(R/'DEVELOPMENT1019.json');assert not d['regression'];reserv=read(R/'RESERVATIONS1019.json');assert read(R/'FRESHNESS_FINAL1019.json')['status']=='PASS'
 f=dict(selected=d['selected'],C=d['C'],shares=[1,4],shape=OPEN,keywords='allA4pairs in numeric order; last2zero; free83card naming',gate_order=d['gate_order'],books=reserv['books'],source_law='unchanged991/995unconditioned verbatim windows;36opening forks and18copied34character passages; disclosed seams',selection='first complete emitted physical witness',owner_rule='>=3of4plants; >=98%characters correct;1011leading-symbol certificate for residuals; separate exact nine-body physical reencryption; all8negatives called with no emitted key',negatives='4independentlywrongcribs plus4structural nulls (one each perplant);300seconds each. Caps with0keys are UNRESOLVED_NO_TEXT, not rejections and not failures.',stop='seal each output before truthcomparison; stop after2failedpositives, no retries or regrading; no newgate starts unless4*C+8*300+120seconds overhead fits deadline',seeds=dict(source='1019100000+100alphabet_index+i',key='1019200000+100alphabet_index+i',wrong='1019300000+100alphabet_index+i',null='1019400000+100alphabet_index+i',search='1019500000+100alphabet_index+i'),stage_deadlines_minutes=dict(first_gate=160,first_eye=190,second_gate=215,research=190,close=210),model_sha256=sha(PR/'MODELS1013.json'),build_sha256=sha(R/'BUILD1019.json'),controls_sha256=sha(R/'CONTROLS1019.json'),extra_controls_sha256=sha(R/'EXTRA_CONTROLS1019.json'),development_sha256=sha(R/'DEVELOPMENT1019.json'),reservations_sha256=sha(R/'RESERVATIONS1019.json'),freshness_refresh_sha256=sha(R/'FRESHNESS_FINAL1019.json'),implementation={name:sha(ROOT/'scripts'/name)for name in ['hy1019_engine.cpp','hy1019_batch.py','hy1019_run.py','hy1019_common.py','hy1019_actions.py','hy1019_develop.py','hy1019_gate.py','hy1019_sourceplant.py','hy1019_nulls.py','hy1019_certificate.py','hy1019_physical.py','hy1019_eye.py','hy1019_eye_nulls.py','hy1019_v3.py','hy1019_longjob.py']})
 write(R/'HYBRID1019.json',f);(R/'GATE1019.md').write_text('# GATE1019\n\n'+json.dumps(f,indent=2,ensure_ascii=False)+'\n')
 menus=[dict(A=A,path=str(PG/f'EYE_MENU_A{A}.json'),sha256=sha(PG/f'EYE_MENU_A{A}.json'),eligible_real=1334 if A==27 else 1280,D1=200)for A in[27,30]]
 eye=dict(portfolio=f['selected'],cap=f['C'],shape=OPEN,menus=menus,packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',null_seeds='1019900000+4j+i; j0English1Finnish; i0..3',null_law='959preservingopenings andisomorphblocks;4certifiednullsbefore any menu conditioning/search; no redraw',access='Only after certified fresh gatePASS. Nullbuilder may parse parent solely to construct/certify; close builder and seal outputs before conditioning process reads Eye packet.',order='four null menus before parent menu; eligible real entries then200D1; do not search shorter ineligible entries; firstkey stops parent; each nullcap with0keys UNRESOLVED_NO_TEXT, continue untouchedentries after cappedentries; every nullmenu must be called completely with no key before parent; anunfinishednullmenu blocksparent',budget='35machine minutes global across bothalphabets, and only before190elapsedminutes. No entry starts unless frozenC+30seconds fits; unrunentriespriced in unsubmittedREQUEST_DRAFT_1019afterREQUEST_DRAFT_1009.',verification='separatephysical ninebody re-encryption, exacttexts/key/rule/commit; A27frozenv3primaryandindependent agree; A30reportexactFinnishverbatim',unexamined_prediction='A frozen1013opening entry yields a legalA4key and readable continuation across all9Eye bodies under unknown83card naming andallkeywords; these menus were unused1013.',prior_all_nine_information='Published bodylengths,83labelframing,openingtrie,isomorphblocks andhistorical all9structural analyses are known. This is not a freshmessage9test.',pins_sha256=sha(R/'PINS1019.json'),helpers_sha256=sha(R/'HELPERS1019.json'),runner_sha256=sha(ROOT/'scripts/hy1019_eye.py'),price_sha256=sha(R/'PRICE1019.json'))
 write(R/'EYE_RUN1019.json',eye);(R/'EYE_RUN1019.md').write_text('# EYE_RUN1019\n\n'+json.dumps(eye,indent=2,ensure_ascii=False)+'\n');clock('stage1_freeze_complete')

def generate(A):
 clock('gate_generate',A=A);assert(R/'PUBLISHED1019.json').exists();f=read(R/'HYBRID1019.json');from hy1019_sourceplant import packet,provenance
 from hy1019_nulls import null904
 jobs=[];j=int(A==30)
 for i,b in enumerate(x for x in f['books']if x['A']==A):
  src=packet(f'A{A}',b['book'],1019100000+100*j+i);assert provenance(src)==1027;rng=random.Random(1019200000+100*j+i);q=list(range(83));rng.shuffle(q);w=[rng.randrange(A),rng.randrange(A),0,0];ct=PHYSICAL.encrypt('M61_A4',w,q,src['plaintext'],A);cr=[p[:n]for p,n in zip(src['plaintext'],OPEN)];write(G/f'answers/gate_A{A}_p{i}.json',dict(text=src['plaintext'],q=q,w=w,source=src))
  wrong=packet(f'A{A}',b['book'],1019300000+100*j+i);wr=[p[:n]for p,n in zip(wrong['plaintext'],OPEN)];assert cr!=wr
  null,cert=null904(ct,1019400000+100*j+i,src['pairs']);assert null is not None and cert['label']=='NULL_CERTIFIED';write(G/f'inputs/gate_A{A}_p{i}_null_cert.json',cert)
  for kind,cipher,crib in [('plant',ct,cr),('wrong',ct,wr),('null',null,cr)]:
   p=default(cipher,crib,A,cap=f['C']if kind=='plant'else 300,limit=1);p['seed']=1019500000+100*j+i;path=G/f'inputs/gate_A{A}_p{i}_{kind}.json';write(path,p);jobs.append(dict(A=A,plant=i,kind=kind,path=str(path),sha256=sha(path)))
 write(R/f'GATE_INPUT_SEAL_A{A}.json',dict(jobs=jobs,before_any_solver_or_answercomparison=True));clock('gate_inputs_sealed',A=A)

def run(A,deadline):
 clock('gate_precheck',A=A,deadline=deadline);f=read(R/'HYBRID1019.json');assert all(sha(ROOT/'scripts'/name)==h for name,h in f['implementation'].items()),'Frozen implementation changed';assert sha(G/'batch_engine')==read(R/'BUILD1019.json')['binary_sha256'];elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();worst=4*f['C']+8*300+120
 if elapsed+worst>min(deadline*60,11400):
  write(R/f'GATE_A{A}.json',dict(A=A,verdict='NOT_STARTED_TIME',positive_passes=0,positive_calls=0,negative_calls=0,caps=0,unrun=12,worst_seconds=worst,elapsed_seconds=elapsed,reason='Frozen worstcase plus120soverhead does not fit stage/globalresearchdeadline. No gateplantgenerated.'));return
 generate(A);jobs=read(R/f'GATE_INPUT_SEAL_A{A}.json')['jobs'];records=[];sums=[];failed=0;decisive=False
 with Batch(A)as b:
  for kind in['plant','wrong','null']:
   for job in(x for x in jobs if x['kind']==kind):
    name=f'gate_A{A}_p{job["plant"]}_{kind}'
    if decisive:records.append(dict(name=name,A=A,plant=job['plant'],kind=kind,status='NOT_RUN_DECISIVE'));continue
    p=read(job['path']);hs,stages,first=portfolio(b,name,p,f['selected'],f['C']if kind=='plant'else 300);sums+=stages;seal(f'GATE_SEAL_{name}.json',stages)
    status='KEY'if hs else'EMPTY'if stages[-1]['status']=='EMPTY'else'UNRESOLVED_NO_TEXT';r=dict(name=name,A=A,plant=job['plant'],kind=kind,status=status,keys=len(hs),caps=sum(s['status']=='UNKNOWN'for s in stages),seconds=sum(s['wall_seconds']for s in stages),first_witness_seconds=first,stage_calls=[s['name']for s in stages])
    if kind=='plant':
     ans=read(G/f'answers/gate_A{A}_p{job["plant"]}.json');c=certificate(dict(w=hs[0]['keyword'],q=hs[0]['q'],text=verify(hs[0],p)),ans,p['ct'],A)if hs else dict(certified=False,correct=0,total=1027,selected_reencrypts=False,planted_reencrypts=False);r.update(pass_owner=passes(c)and first is not None and first<=f['C'],within_budget=first is not None and first<=f['C'],certificate=c);failed+=not r['pass_owner'];decisive=failed>=2
    else:r['negative_no_key']=not hs;decisive=bool(hs)
    records.append(r);write(G/f'gate_A{A}_progress.json',records)
 seal(f'GATE_OUTPUT_SEAL_A{A}.json',sums);pos=[r for r in records if r['kind']=='plant'];neg=[r for r in records if r['kind']!='plant'];npass=sum(r.get('pass_owner',False)for r in pos);ncalls=sum('keys'in r for r in neg);passed=npass>=3 and ncalls==8 and all(r.get('negative_no_key',False)for r in neg)
 write(R/f'GATE_A{A}.json',dict(A=A,verdict='PASS'if passed else'FAIL',positive_passes=npass,positive_calls=sum('keys'in r for r in pos),negative_calls=ncalls,negative_empty=sum(r['status']=='EMPTY'for r in neg),negative_unresolved=sum(r['status']=='UNRESOLVED_NO_TEXT'for r in neg),negative_keys=sum(r.get('keys',0)for r in neg),caps=sum(r.get('caps',0)for r in records),unrun=sum('keys'not in r for r in records),records=records));clock('gate_complete',A=A,verdict='PASS'if passed else'FAIL',positive_passes=npass)
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:run(int(sys.argv[2]),int(sys.argv[3]))
