"""One frozen original Eye import, exact legality and parent-matched nulls."""
from fv1148_campaign import *
from fv1148_count import random_packet
from fv1148_solver import hill_blocks,row_vectors,basis,nullspace

ARMS=[dict(model='QTRIFID125',setting={}),dict(model='HILL5',setting=dict(k=2)),dict(model='HILL5',setting=dict(k=3)),dict(model='HILL83',setting=dict(k=2))]

def calibration():
 clock('stage5_synthetic_calibration_before');rows=[]
 for arm in ARMS:
  calls=[]
  for i in range(64):
   seed=1148250000+i
   for conditioned in [False,True]:
    ct=random_packet(seed,conditioned);o=dispatch(arm['model'],ct,arm['setting'],cap=5);calls.append(dict(seed=seed,opening_conditioned=conditioned,status=o['status']))
  rows.append(dict(**arm,Hstar=1027,iid_SAT=sum(c['status']=='SAT' for c in calls if not c['opening_conditioned']),iid_trials=64,conditioned_SAT=sum(c['status']=='SAT' for c in calls if c['opening_conditioned']),conditioned_trials=64,UNKNOWN=sum(c['status']=='UNKNOWN' for c in calls),calls=calls))
 write(R/'HORIZON_CALIBRATION1148.json',dict(status='SYNTHETIC_BEFORE_EYE',Hstar=1027,rows=rows,conditioned_law='Exact published36forks/49mask by sequentialprefixcopyandforkinequality, same1145constructor. No claim of uniform conditional distribution or matchedhistogram. Same64seeds paired across arms,not512independentpackets.',histogram_nulls='ActualEyehistogram and originalisomorphspans are matched byfourparentnullsonlyaftertheoneimport. Syntheticpilotnulls matchedtheirsyntheticparents.'))
 clock('stage5_synthetic_calibration_complete',rates=[(r['model'],r['setting'],r['iid_SAT'],r['conditioned_SAT'],r['UNKNOWN']) for r in rows]);checkpoint('stage5 synthetic iid and opening-conditioned exact horizon calibration')

def freeze():
 clock('stage5_freeze_before');g=read(R/'OWNER_GATE1148.json')
 assert g['Eye_decodes_authorized']==0,'Implement earned gated route before import if a class passes.'
 write(R/'FREEZE1148.json',dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',route='EXACT_LEGALITY_ONLY',arms=ARMS,Hstar=1027,source='data/derived/messages.json',source_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',packet_sha256=PACKET_SHA,framing='933/959c1onward,c0discarded;E1,W1,E2,W2,E3,W3,E4,W4,E5,bodylengths98,102,117,101,136,123,118,119,113.',recovery_authorization='No ownergatepassed. No Eyelanguagesearchor fittedreadablerecovery. Any SATtext is an arbitrary legal witness only, scoredreport-only withunchangedA27v3.',prediction='For each of114Trifidperiod/orientationclasses does inverse support exceed27? For each GL6/GL9F5arm orGL2F83arm does any legal A27source/keyexist? This quantifies all stated table/matrix keys; it is not a small keyword menu.',known_all_nine_information='83labelset,zero count768,nearflatness,nodoubles,36openingforks,49mask,1054isomorphcounts,1100F,1085transport,prior1145digittranspositionandpads. These are exposed priors, not fresh predictions. The inverse-fractionation and inverse-matrix legality outcomes are unexamined underthisnew frozenmodelmenu.',classdef=pin(R/'CLASSDEF1148.json'),screen=pin(R/'FAMILY_SCREEN1148.json'),countgate=pin(R/'COUNTGATE1148.json'),power=pin(R/'POWER1148.json'),owner_gate=pin(R/'OWNER_GATE1148.json'),calibration=pin(R/'HORIZON_CALIBRATION1148.json'),readability=pin(R/'READABILITY1148.json'),null_seeds=list(range(1148300000,1148300004)),null_law='Frozenfv1148persistent4blockswap:exactperbodyglyph/digithistograms,first49andallactualforks,all1054detectedspans/borders,no-doubles,>=30changes,changedglobalpartition;cap20000. Anyfailurepreservedandnoclaimofstrictnullcredit.',runtime=[pin(ROOT/'scripts'/s) for s in ['fv1148_common.py','fv1148_models.py','fv1148_solver.py','fv1148_rows.cpp','fv1148_eye.py','fv1148_nulls.py','fv1148_metrics125.cpp']],stage_cap_seconds=1200,percall_cap_seconds=30,on_cap='UNKNOWN andREQUEST_DRAFT_1148_READY,noautomaticrerun.',extra_certificate='If identitytailalreadyrefutesHill, also check the necessary complete-block inverse-high-row constraints withouttails. Insufficient rowrank refutes the wholematrixspace independently of tailconvention. SeparateCPcertificate searches for any rowoutside the returnedcandidate span; exactUNSAT certifies that rankbound.'))
 clock('stage5_freeze_complete');checkpoint('stage5 FREEZE1148 exact all-key legality before single Eye import')

def independent_qcells(ct,p,o):
 cells=[]
 for row in ct:
  rr=[];period=p or len(row)
  for t in range(0,len(row),period):
   n=min(period,len(row)-t)
   for i in range(n):
    v=0
    for axis in range(3):
     z=axis*n+i;g=row[t+z//3];j=o.index(z%3);digit=(g//[25,5,1][j])%5;v=5*v+digit
    rr.append(v)
  cells.append(rr)
 return cells

def independent_hill_span(C,rows,q,n,cap=10):
 from ortools.sat.python import cp_model
 B=basis(rows,q);ann=nullspace(B,q,n);m=cp_model.CpModel();v=[m.new_int_var(0,q-1,f'v{i}') for i in range(n)]
 for i,c in enumerate(C):
  r=m.new_int_var(0,1 if q==5 else 26,f'r{i}');m.add_modulo_equality(r,sum(x*y for x,y in zip(v,c)),q)
 outside=[]
 for i,a in enumerate(ann):
  z=m.new_int_var(0,q-1,f'z{i}');m.add_modulo_equality(z,sum(x*y for x,y in zip(a,v)),q);b=m.new_bool_var(f'o{i}');m.add(z!=0).only_enforce_if(b);m.add(z==0).only_enforce_if(b.Not());outside.append(b)
 m.add_bool_or(outside);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=cap;status=s.solve(m)
 return dict(status=s.status_name(status),seconds=s.wall_time,candidate_span_rank=len(B),n=n,field=q,meaning='UNSATmeansnolegalinverse rowoutsideenumeratedcandidate span. This independently certifies that candidate row span is complete; a full invertibleinverse needskF5highrows or nF83source rows. ConstraintencoderusesCPmodulararithmetic,independentofnativevectorcensus.')

def certificate(arm,ct,out):
 model=arm['model'];st=arm['setting']
 if model=='QTRIFID125':
  rows=[]
  for c in out['counts']:
   cells=independent_qcells(ct,c['period'],c['orientation']);used=set(flatten(cells));assert len(used)==c['distinct_cells'];rows.append(dict(period=c['period'],orientation=c['orientation'],distinct_cells=len(used),first28distinct=sorted(used)[:28]))
  assert (min(c['distinct_cells'] for c in rows)<=27)==(out['status']=='SAT')
  return dict(status='PASS',method='Independent scalar coordinate-position inversion',rows=rows,minimum_distinct_cells=min(c['distinct_cells'] for c in rows),required_maximum=27)
 q=5 if model=='HILL5' else 83;k=st['k'];n=3*k if q==5 else k;C,tails=hill_blocks(ct,k,q);rows,audit=row_vectors(C,q,n,2 if q==5 else 27,cap=15);r=rank(rows,q);cert=dict(tail_bad=[(b,t,g) for b,t,g in tails if g>=27],complete_blocks_audit=audit,complete_block_candidate_rank=r,required_rank=k if q==5 else n)
 if audit['status']=='COMPLETE' and r<(k if q==5 else n):cert.update(independent=independent_hill_span(C,rows,q,n),tail_free_core_UNSAT=True)
 else:cert['tail_free_core_UNSAT']=False
 return cert

def run():
 clock('stage5_import_before');frozen(R/'FREEZE1148.json');assert not (R/'EYE_IMPORT_STARTED1148.json').exists(),'ONE_IMPORT_ONLY';rel=str(R.relative_to(ROOT))+'/FREEZE1148.json';commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
 write(R/'EYE_IMPORT_STARTED1148.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=commit,original_file_reads=1));start=time.monotonic()
 raw=(ROOT/'data/derived/messages.json').read_bytes()  # Sole original import.
 assert hashlib.sha256(raw).hexdigest()==read(R/'FREEZE1148.json')['source_sha256'];d=json.loads(raw)['messages'];ct=[d[n]['values'][1:] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
 ip=G/'inputs/EYE_INPUT1148.json';write(ip,dict(ciphertext=ct));assert sha(ip)==PACKET_SHA;assert all(full_facts(ct)[k] for k in ['range83','no_doubles','mask49','F'])
 ns=[]
 for i in range(4):
  child,cert=make(ct,1148300000+i);cp=G/f'outputs/EYE_NULL_CERT{i}.json';write(cp,cert);np_=G/f'inputs/EYE_NULL{i}.json'
  if child is not None:write(np_,dict(ciphertext=child))
  ns.append(dict(case=i,seed=1148300000+i,input=pin(np_) if child is not None else None,certificate=pin(cp)))
 write(R/'EYE_INPUT_SEAL1148.json',dict(original_imports=1,freeze_commit=commit,input=pin(ip),nulls=ns));checkpoint('stage5 seal one Eye import and four exact histogram/isomorph parent nulls')
 calls=[];pending=[]
 for arm in ARMS:
  for typ,i,p in [('Eye',None,pin(ip))]+[('null',r['case'],r['input']) for r in ns]:
   if p is None:pending.append(dict(**arm,kind=typ,case=i,reason='NULL_CONSTRUCTOR_FAILURE'));continue
   if time.monotonic()-start>=1200:pending.append(dict(**arm,kind=typ,case=i,reason='STAGE20MINCAP'));continue
   op=G/f'outputs/EYE_{arm["model"]}_{arm["setting"].get("k",0)}_{typ}_{i}.json';c=call(arm['model'],arm['setting'],ROOT/p['path'],op,cap=35);c.update(kind=typ,case=i,Hstar=1027);calls.append(c)
   if c['status']=='UNKNOWN':pending.append(c)
   print('EYE_LEGALITY',arm,typ,i,c['status'],flush=True)
 write(R/'EYE_OUTPUT_SEAL1148.json',dict(status='SEALED_BEFORE_REPORT_READOUT',calls=calls,pending=pending,seconds=time.monotonic()-start))
 if pending:write(R/'REQUEST_DRAFT_1148_READY.json',dict(status='READY',pending=pending,freeze=pin(R/'FREEZE1148.json'),scope='Unfinished exactlegality remainsUNKNOWN;noautomaticnewfit.'))
 clock('stage5_outputs_complete',calls=len(calls),pending=len(pending));checkpoint('stage5 seal all exact Eye and parent-null legality outputs')

def grade():
 from fv1148_readability import assess
 clock('stage5_certificate_readout_before');frozen(R/'EYE_OUTPUT_SEAL1148.json');rows=[];accepted=0;start=time.monotonic()
 for c in read(R/'EYE_OUTPUT_SEAL1148.json')['calls']:
  o=read(ROOT/c['output']['path']);ct=read(ROOT/c['input']['path'])['ciphertext'];arm=dict(model=c['model'],setting=c['setting']);r={k:c[k] for k in ['model','setting','kind','case','status','Hstar']};r['certificate']=certificate(arm,ct,o)
  for w in witnesses(c['model'],o):assert independent_encrypt(c['model'],w['key'],w['plaintext'],w if c['model']=='QTRIFID125' else c['setting'])==ct
  if o['status']=='SAT':
   w=witnesses(c['model'],o)[0];r['A27_v3']=assess(w['plaintext']);r['literal_reencrypts']=True;accepted+=int(r['A27_v3']['accepted_v3'])
   if r['A27_v3']['accepted_v3']:write(R/'ALERT1148.json',dict(status='A27_V3_REPORT_ONLY_POSITIVE_REQUIRES_PLAINTEXT_INSPECTION',call=r,output=c['output'],scope='Legalitywitness,notgatedreadablerecovery. No solutionclaimfromscorealone.'))
  rows.append(r)
 write(R/'EYE_VERDICTS1148.json',dict(status='COMPLETE',rows=rows,calibration=pin(R/'HORIZON_CALIBRATION1148.json'),gated_decodes=0,A27_v3_accepts=accepted,readable_plaintexts=0 if accepted==0 else 'REQUIRES_INSPECTION',qualification='ExactUNSATquantifiesallkeyswithinthefrozennumericmodels. Unknownoutputrenaming,padded/stealingtails,affinematrixoffsets,continuousunflushedblocks,largeralphabetsandotherperiodsarenotinthisscope. ParentnullsdependonEye,notindependentpvalues.'))
 clock('stage5_complete',calls=len(rows),A27_v3_accepts=accepted,certificate_seconds=time.monotonic()-start);checkpoint('stage5 independent all-key certificates and Eye readout')

if __name__=='__main__':globals()[sys.argv[1]]()
