"""Frozen plant/null pilot with ciphertext-only solver processes and seals."""
from fv1148_sources import *
from fv1148_solver import dispatch
from fv1148_screen import full_facts
from fv1148_nulls import make,metrics125

def active(kind='pilot'):
 rows=[dict(model=r['model'],setting=dict(k=r['k']) if 'k' in r else {}) for r in read(R/'COUNTGATE1148.json')['rows'] if r['admitted']]
 if kind=='gate':rows=[r for r in rows if r['model'] in read(R/'POWER1148.json')['gate_eligible']]
 return rows

def setting_for(model,case,k=None):
 if model=='QTRIFID125':return dict(period=[3,7,13,0][case],orientation=[[0,1,2],[2,1,0],[1,0,2],[2,0,1]][case],mode='RESET')
 return dict(k=k,mode='RESET')

def freeze():
 clock('stage3_protocol_before');rows=active()
 write(R/'POWER_PROTOCOL1148.json',dict(status='FROZEN_BEFORE_PLANTS',rows=rows,countgate=pin(R/'COUNTGATE1148.json'),seeds=dict(pilot=list(range(1148100000,1148100004)),nulls=list(range(1148150000,1148150004)),gate=list(range(1148400000,1148400004)),gate_nulls=list(range(1148450000,1148450004))),settings='QTRIFIDcaseperiods3,7,13,wholebody;orientations012,210,102,201; otherarmsfixedk. Key uniform injection/GLmatrix from case seed, drawn exactlyonce. No key/source redraw.',source='Freshbookcase0..3forpilot,4..7forgate. Pinned m96source identity-emission constructor makes verbatim normalizedprosewindows with published36sourceforks,49mask,18copygeometry and source no-doubles. It does not condition on these new encoders. Encryptonce and record every emitted source-contract failure.',success_rule=read(R/'PINS1148.json')['owner_rule'],pilot_rule='FULL_POWERED iff >=3/4owner-successplants, all four emitted plant source contracts pass, all strict null outputs EMPTY(nonreadable). EXCLUSION_POWERED only if all4full-contractplantsSAT with exactwitness and all4strictnullsUNSAT, without readable recovery power. OtherwiseWALL. A failedcontract earns0powercredit regardless of selected accuracy.',emitted_contract='range0..82,exactly83labels,zero bodydoubles,all36openingforks,49mask,unchanged1054thresholds including flatness,offsetisomorphcounts,closures,noncommuting,12copies,andF.',nulls='Before Eyeimport, strict synthetic nulls preserve THEIR OWN PLANT glyph/digit histograms and detectedisomorphspans,first49,actualopeningforks. The actualEyehistogram/parent is unavailable bypolicyuntilStage5. ActualEyeparentnulls1148300000..3willmatchtheEyeexactly then. Source-invalidparentsyielddiagnosticnulls only, neverfreshpowercredit.',null_runtime=pin(ROOT/'scripts/fv1148_nulls.py'),selection='Exactunknown-keySATdecoder;QTRIFIDselectfirstSATperiod/orientationincanonicalmenu then ascendingcelltonameassignment. Hillselectfirstindependenthighrowcombination and first completebasis-transversal. No planted text, crib, language scorer or answer goes tosolver. This is a real legal decoder, not a promise of language-identifiable selection.',cap_seconds=90,solver_runtime=[pin(ROOT/'scripts'/s) for s in ['fv1148_models.py','fv1148_solver.py','fv1148_rows.cpp']],procedural_sealing='Input/answerhashseal pushed before separateciphertext-onlysolvercalls. Outputhashseal pushed before evaluatoropensanswers. Sameexecutor, noOSsecrecy or independenthumanblindness claimed.'))
 clock('stage3_protocol_complete');checkpoint('stage3 freeze fresh source key null and exact selection rules')

def generate(kind='pilot'):
 clock(f'stage3_{kind}_inputs_before');frozen(R/'POWER_PROTOCOL1148.json');books=read(R/'SOURCES1148.json')['books'];records=[]
 base=1148100000 if kind=='pilot' else 1148400000;nbase=1148150000 if kind=='pilot' else 1148450000
 for i in range(4):
  book=books[i+(0 if kind=='pilot' else 4)];pt,prov=prose(base+i,book);assert pt is not None,prov
  for row in active(kind):
   model=row['model'];st=setting_for(model,i,row['setting'].get('k'));key=draw_key(model,base+i,st);ct=encrypt(model,key,pt,st);assert independent_encrypt(model,key,pt,st)==ct
   f=full_facts(ct);im=metrics125(ct);contract=dict(range83=f['range83'],all83=f['labels']==83,no_doubles=f['no_doubles'],forks=f['forks']==36,mask49=f['mask49'],F=f['F'],flat=f['pearson']<=180 and f['max_count']<=35,copies=im['copies_found']>=12,detected=im['detected']>=18,non_identity=im['non_identity']>=18,merged=im['merged']>=12,closures=im['closures']>=7,noncommuting=im['noncommuting']>=119)
   tag=f'{kind}_{model}_{row["setting"].get("k",0)}_{i}';ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json';write(ip,dict(ciphertext=ct));write(ap,dict(seed=base+i,book=book['book'],plaintext=pt,key=key,setting=st,source=prov))
   child,cert=make(ct,nbase+i);cp=G/f'outputs/nullcert_{tag}.json';write(cp,cert);np_=G/f'inputs/null_{tag}.json'
   if child is not None:write(np_,dict(ciphertext=child))
   records.append(dict(model=model,k=row['setting'].get('k'),case=i,seed=base+i,setting=st,input=pin(ip),answer=pin(ap),emitted_facts=f,isomorph_metrics=im,source_contract=contract,source_contract_pass=all(contract.values()),null_seed=nbase+i,null_input=pin(np_) if child is not None else None,null_certificate=pin(cp),null_strict_credit=all(contract.values()) and child is not None))
   print('PLANT',model,i,'contract',all(contract.values()),'failed',[s for s,v in contract.items() if not v],flush=True)
 write(R/f'{kind.upper()}_INPUT_SEAL1148.json',dict(status='SEALED_BEFORE_SOLVER',records=records,protocol=pin(R/'POWER_PROTOCOL1148.json')));clock(f'stage3_{kind}_inputs_complete',plants=len(records));checkpoint(f'stage3 seal {kind} ciphertexts answers hashes and strict matching receipts')

def call(model,setting,ip,op,cap=90):
 start=time.monotonic()
 try:
  r=subprocess.run([sys.executable,str(ROOT/'scripts/fv1148_solver.py'),'solve',model,json.dumps(setting),str(ip),str(op)],capture_output=True,text=True,timeout=cap,check=True)
  o=read(op);status=o['status']
 except subprocess.TimeoutExpired:write(op,dict(status='UNKNOWN',reason='PER_CALL_CAP'));status='UNKNOWN'
 return dict(model=model,setting=setting,input=pin(ip),output=pin(op),status=status,seconds=time.monotonic()-start)

def solve(kind='pilot'):
 clock(f'stage3_{kind}_solve_before');frozen(R/f'{kind.upper()}_INPUT_SEAL1148.json');calls=[]
 for row in read(R/f'{kind.upper()}_INPUT_SEAL1148.json')['records']:
  for typ,p in [('plant',row['input']),('null',row['null_input'])]:
   if p is None:continue
   tag=f'{kind}_{row["model"]}_{row["k"]}_{row["case"]}_{typ}';op=G/f'outputs/{tag}.json';c=call(row['model'],row['setting'],ROOT/p['path'],op);c.update(case=row['case'],kind=typ,k=row['k']);calls.append(c)
   print('PILOT_SOLVE',row['model'],row['case'],typ,c['status'],round(c['seconds'],3),flush=True)
 write(R/f'{kind.upper()}_OUTPUT_SEAL1148.json',dict(status='SEALED_BEFORE_GRADING',calls=calls));clock(f'stage3_{kind}_outputs_complete',calls=len(calls));checkpoint(f'stage3 seal all {kind} solver outputs before answer grading')

def witnesses(model,out):
 if out['status']!='SAT':return []
 if model=='QTRIFID125':return out['candidates']
 return [out]

def grade(kind='pilot'):
 from fv1148_readability import assess
 clock(f'stage3_{kind}_grade_before');frozen(R/f'{kind.upper()}_OUTPUT_SEAL1148.json');inputs=read(R/f'{kind.upper()}_INPUT_SEAL1148.json')['records'];calls=read(R/f'{kind.upper()}_OUTPUT_SEAL1148.json')['calls'];rows=[]
 for arm in active(kind):
  model=arm['model'];cases=[];nulls=[]
  for r in inputs:
   if r['model']!=model:continue
   for typ in ['plant','null']:
    c=next((c for c in calls if c['model']==model and c['case']==r['case'] and c['kind']==typ),None)
    if c is None:
     nulls.append(dict(case=r['case'],status='NULL_CONSTRUCTOR_FAILURE',strict_credit=False));continue
    o=read(ROOT/c['output']['path']);ct=read(ROOT/c['input']['path'])['ciphertext'];rec=dict(case=r['case'],status=o['status'],source_contract_pass=r['source_contract_pass'],null_strict_credit=r['null_strict_credit'],returned_keys=0)
    ws=witnesses(model,o)
    for w in ws:
     st=w if model=='QTRIFID125' else r['setting'];assert independent_encrypt(model,w['key'],w['plaintext'],st)==ct;rec['returned_keys']+=1
    if ws:
     w=ws[0];rec['A27_v3']=assess(w['plaintext']);rec['literal_reencrypts']=True
     if typ=='plant':
      a=read(ROOT/r['answer']['path']);assert independent_encrypt(model,a['key'],a['plaintext'],a['setting'])==ct;correct=sum(x==y for x,y in zip(flatten(a['plaintext']),flatten(w['plaintext'])));rec.update(correct=correct,total=1027,accuracy=correct/1027,residual_equivalence_certified=True,owner_success=correct/1027>=.98)
    if typ=='plant':rec.setdefault('owner_success',False);cases.append(rec)
    else:rec['EMPTY']=o['status']=='UNSAT' or bool(ws) and not rec['A27_v3']['accepted_v3'];nulls.append(rec)
  successes=sum(c['owner_success'] and c['source_contract_pass'] for c in cases);strict=all(r['source_contract_pass'] for r in cases) and all(n.get('null_strict_credit') for n in nulls) and len(nulls)==4
  full=successes>=3 and strict and all(n.get('EMPTY',False) for n in nulls)
  exclusion=strict and all(c['status']=='SAT' for c in cases) and all(n['status']=='UNSAT' for n in nulls)
  verdict='FULL_POWERED' if full else 'EXCLUSION_POWERED' if exclusion else 'WALL'
  rows.append(dict(model=model,k=arm['setting'].get('k'),verdict=verdict,owner_success_plants=successes,raw_98percent_successes=sum(c.get('owner_success',False) for c in cases),source_contract_passes=sum(c['source_contract_pass'] for c in cases),cases=cases,nulls=nulls,reason=None if full or exclusion else 'Frozen emitted source contract and/or exact decoder selection do not meet power rule. Source-invalid diagnostic cohorts cannot authorize a gate.'))
 write(R/('POWER1148.json' if kind=='pilot' else 'OWNER_GATE1148.json'),dict(status='COMPLETE',rows=rows,gate_eligible=[r['model'] for r in rows if r['verdict']=='FULL_POWERED'],Eye_decodes_authorized=sum(r['verdict']=='FULL_POWERED' for r in rows) if kind=='gate' else 0));clock(f'stage3_{kind}_complete',verdicts=[r['verdict'] for r in rows]);checkpoint(f'stage3 grade {kind} exact re-encryption and owner rule')

def gate():
 clock('stage4_before');power=read(R/'POWER1148.json');eligible=power['gate_eligible']
 if not eligible:
  write(R/'OWNER_GATE1148.json',dict(status='NOT_AUTHORIZED_NO_FULL_POWERED_CLASS',rows=[dict(model=r['model'],k=r.get('k'),gate='NOT_RUN',reason='Pilot'+r['verdict']) for r in power['rows']],eligible=[],Eye_decodes_authorized=0,seeds_reserved_unused=list(range(1148400000,1148400004)),null_seeds_reserved_unused=list(range(1148450000,1148450004))))
  clock('stage4_complete',authorized=0);checkpoint('stage4 owner gate not authorized after pilot WALLs');return
 generate('gate');solve('gate');grade('gate');clock('stage4_complete',authorized=read(R/'OWNER_GATE1148.json')['Eye_decodes_authorized']);checkpoint('stage4 fresh owner gate completed')

if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
