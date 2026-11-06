"""Fresh unknown-tree compression pilot; input/output seals precede grading."""
from fd3b_1153_count import *
from fd3b_1153_sources import prose
from fd3b_1153_screen import metrics,checks
from fd3b_1153_nulls import detect
# Exact1148blockswap law, generalized only to the actual emitted lengths.
nullns=dict(globals(),flatten=flat,digits=lambda g:[g//25,g//5%5,g%5])
defs(ROOT/'scripts/fv1148_nulls.py',{'make'},nullns)
_nullmake=nullns['make']
def make_null(parent,seed):
 nullns['L']=list(map(len,parent));return _nullmake(parent,seed)

def active():return [r for r in read(R/'COUNTGATE1153.json')['unknown_tree_menus'] if r['admitted']]
def freeze():
 clock('stage4_protocol_before')
 write(R/'POWER_PROTOCOL1153.json',dict(status='FROZEN_BEFORE_PLANTS',arms=[dict(codec=r['codec'],layer=r['layer']) for r in active()],trees='Actual tree ENGLISH,UNIFORM,ENGLISH,UNIFORM across4cases. Solver sees onlyradix/MENU and layer; exactfirstSATbranch/key inENGLISH,UNIFORMorder, not the actual tree. Both trees paid byCOUNT.',source='Pinned1141identityemission verbatim-prose windowconstructor. PlaintextbodylengthsL,36forks,49mask,18copiedpassages; copies and no-double source are artificial source-law assumptions. Books0..3fromSOURCES1150,4..7reservedforgate. One key draw percase shared acrossliteralbranches, no redraw/cropping/padding.',seeds=list(range(1150100000,1150100004)),null_seeds=list(range(1150150000,1150150004)),gate_seeds=list(range(1150400000,1150400004)),gate_null_seeds=list(range(1150450000,1150450004)),owner_rule=read(R/'PINS1153.json')['owner_rule'],source_contract='Emitted lengthsL,range0..82,83labels,no doubles,allopeningforks,mask,1054counts andflatness,F. Undefinedquinarypacking or lengthfailure isWALL, even ifselectedplaintextperfect. No source repair, key redraw or emitter conditioning.',nulls='Strict1148persistent4blockswaps on THEIR OWN emitted plant, matching glyph/digit histograms,actualforks,first49,isomorphspans and border locks,>=30changedcells,changedglobalpartition. For source-invalid parents these are diagnostic; no gate credit. For undefined parents no legalciphertext exists and strictnullconstruction is mathematically inapplicable; reportthatWALL.',budget_seconds=45,FULL_POWERED='>=3/4 owner successes plus4/4 complete emitted sourcecontracts and4strictnonreadablenulls. An unpassedpilot authorizes no gate. A tree/menu/key otherthanplanted must canonically re-emit exactly everybody; >=98%characters and allresiduals certified equivalent. Unique plaintext models requireexact.',sealing='Committedinputandanswerhashesbeforeseparateciphertext-onlysolverprocesses; committedoutputs before answergrading. Sameexecutor, noOSsecrecy orindependenthumanblindness claimed.',runtime=[pin(ROOT/'scripts'/x) for x in ['fd3b_1153_campaign.py','fd3b_1153_count.py','fd3b_1153_models.py','fd3b_1153_solver.py','fd3b_1153_sources.py']]))
 clock('stage4_protocol_complete');checkpoint('stage4 freeze unknown tree pilot source keys nulls and owner rule')
def generate():
 clock('stage4_generate_before');frozen(R/'POWER_PROTOCOL1153.json');books=read(R/'SOURCES1153.json')['books'];rows=[]
 for i in range(4):
  pt,prov=prose(1150100000+i,books[i]);assert pt is not None,prov
  for arm in active():
   codec=arm['codec'];actual=codec.replace('MENU','ENGLISH' if i%2==0 else 'UNIFORM');layer=arm['layer'];key=draw_key(layer,1150100000+i);raw=raw_encode(actual,pt);defined=all(x<83 for x in flat(raw));ct=layer_encode(raw,layer,key) if defined else None;tag=f'{codec}_{layer}_{i}';ip=G/f'inputs/pilot_{tag}.json';ap=G/f'answers/pilot_{tag}.json';write(ap,dict(seed=1150100000+i,book=books[i]['book'],plaintext=pt,actual_codec=actual,key=key,source=prov,raw=raw));write(ip,dict(ciphertext=ct,undefined_reason=None if defined else 'QUINARY_PACK_OUTSIDE83'))
   contract={};cert=None;np=None
   if defined:
    assert independent_encode(actual,pt,layer,key)==ct;m=metrics(ct);contract=checks(m)|dict(printed_lengths=m['lengths']==L,defined=True);child,cert=make_null(ct,1150150000+i)
    if child is not None:np=G/f'inputs/null_{tag}.json';write(np,dict(ciphertext=child))
   else:m=dict(raw_lengths=list(map(len,raw)),illegal_trigrams=sum(x>=83 for x in flat(raw)));contract=dict(defined=False)
   cp=G/f'outputs/nullcert_{tag}.json';write(cp,cert or dict(status='NO_LEGAL_PARENT',reason='Compressionpackingoutside0..82: frozenkeylayer is undefined. No replacementsource/keydraw.'))
   rows.append(dict(codec=codec,layer=layer,case=i,seed=1150100000+i,input=pin(ip),answer=pin(ap),defined=defined,metrics=m,source_contract=contract,source_contract_pass=all(contract.values()),null_seed=1150150000+i,null_input=pin(np) if np else None,null_certificate=pin(cp)))
 write(R/'PILOT_INPUT_SEAL1153.json',dict(status='SEALED_BEFORE_SOLVING',rows=rows));clock('stage4_inputs_complete',plants=len(rows));checkpoint('stage4 seal fresh plants and strict diagnostic nulls before solving')

def call(codec,layer,ip,op,cap=45):
 # Current process is bookkeeping only; a single numerical child owns all
 # native calls and is reaped on timeout. PID receipts are repositorylocal.
 start=time.monotonic();packet=read(ip)
 if packet.get('ciphertext') is None:write(op,dict(status='UNDEFINED_SOURCE_CONTRACT',reason=packet['undefined_reason']));return dict(status='UNDEFINED_SOURCE_CONTRACT',input=pin(ip),output=pin(op),seconds=0)
 child=subprocess.Popen([sys.executable,str(ROOT/'scripts/fd3b_1153_campaign.py'),'child',codec,layer,str(ip),str(op),str(cap)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);write(G/'tmp/current_child.json',dict(pid=child.pid,codec=codec,layer=layer,input=str(ip),started_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 try:out,err=child.communicate(timeout=cap+2)
 except subprocess.TimeoutExpired:child.kill();out,err=child.communicate();write(op,dict(status='UNKNOWN',reason='OWNED_CHILD_WATCHDOG_CAP'))
 if child.returncode and not op.exists():write(op,dict(status='UNKNOWN',reason='CHILD_ERROR',returncode=child.returncode,stderr=err[-3000:]))
 return dict(status=read(op)['status'],input=pin(ip),output=pin(op),seconds=time.monotonic()-start)
def child():
 codec,layer,ip,op,cap=sys.argv[2:];write(op,menu_solve(codec,read(ip)['ciphertext'],layer,float(cap)))
def solve_pilot():
 clock('stage4_pilot_solve_before');frozen(R/'PILOT_INPUT_SEAL1153.json');calls=[]
 for r in read(R/'PILOT_INPUT_SEAL1153.json')['rows']:
  for kind,p in [('plant',r['input']),('null',r['null_input'])]:
   if p is None:continue
   op=G/f'outputs/pilot_{r["codec"]}_{r["layer"]}_{r["case"]}_{kind}.json';c=call(r['codec'],r['layer'],ROOT/p['path'],op);c.update(codec=r['codec'],layer=r['layer'],case=r['case'],kind=kind);calls.append(c)
 write(R/'PILOT_OUTPUT_SEAL1153.json',dict(status='SEALED_BEFORE_ANSWER_GRADING',calls=calls));clock('stage4_outputs_complete');checkpoint('stage4 seal every unknown tree pilot output before answer grading')
def grade():
 from fd3b_1153_readability import assess
 clock('stage4_grade_before');frozen(R/'PILOT_OUTPUT_SEAL1153.json');calls=read(R/'PILOT_OUTPUT_SEAL1153.json')['calls'];rows=[]
 for arm in active():
  cases=[];nulls=[]
  for r in read(R/'PILOT_INPUT_SEAL1153.json')['rows']:
   if (r['codec'],r['layer'])!=(arm['codec'],arm['layer']):continue
   a=read(ROOT/r['answer']['path'])
   for kind in ['plant','null']:
    c=next((x for x in calls if x['codec']==r['codec'] and x['layer']==r['layer'] and x['case']==r['case'] and x['kind']==kind),None);rec=dict(case=r['case'],status=c['status'] if c else 'NO_LEGAL_PARENT_NULL',source_contract_pass=r['source_contract_pass'])
    if c:
     o=read(ROOT/c['output']['path'])
     if o['status']=='SAT':
      ct=read(ROOT/c['input']['path'])['ciphertext'];assert independent_encode(o['selected_codec'],o['plaintext'],r['layer'],o['key'])==ct;rec.update(literal_reencrypts=True,selected_codec=o['selected_codec'],A27_v3=assess(o['plaintext']))
      if kind=='plant':
       correct=sum(x==y for ar,br in zip(a['plaintext'],o['plaintext']) for x,y in zip(ar,br));exact=o['plaintext']==a['plaintext'];same_lengths=list(map(len,a['plaintext']))==list(map(len,o['plaintext']));equiv=bool(rec['literal_reencrypts']);rec.update(correct=correct,total=1027,selected_plaintext_length=sum(map(len,o['plaintext'])),exact_plaintext=exact,accuracy=correct/1027,residual_equivalence_certified=equiv,owner_success=same_lengths and correct>=math.ceil(.98*1027) and equiv)
    if kind=='plant':rec.setdefault('correct',0);rec.setdefault('total',1027);rec.setdefault('owner_success',False);cases.append(rec)
    else:rec['nonreadable']=rec['status']=='UNSAT' or rec['status']=='SAT' and not rec['A27_v3']['accepted_v3'];nulls.append(rec)
  contract=sum(c['source_contract_pass'] for c in cases);success=sum(c['owner_success'] and c['source_contract_pass'] for c in cases);powered=contract==4 and success>=3 and len(nulls)==4 and all(n['nonreadable'] for n in nulls)
  rows.append(dict(codec=arm['codec'],layer=arm['layer'],verdict='FULL_POWERED' if powered else 'WALL',source_contract_passes=contract,owner_success_plants=success,raw_owner_successes=sum(c['owner_success'] for c in cases),cases=cases,nulls=nulls,reason=None if powered else 'Frozen compression/emission contract and/or selected unknown-tree recovery/nulls fail. Undefined packing is not replaced or conditioned away.'))
 write(R/'POWER1153.json',dict(status='COMPLETE',rows=rows,FULL_POWERED=[dict(codec=r['codec'],layer=r['layer']) for r in rows if r['verdict']=='FULL_POWERED']))
 if any(r['verdict']=='FULL_POWERED' for r in rows):write(R/'REQUEST_DRAFT_1150_READY.json',dict(status='READY',reason='A class earnedFULL_POWERED; fresh gate must be executed before any readable Eye decode. Preparedcode here stops instead of substituting pilot success for the owner gate.',arms=[r for r in rows if r['verdict']=='FULL_POWERED']))
 else:write(R/'OWNER_GATE1153.json',dict(status='NOT_AUTHORIZED_AFTER_PILOT_WALLS',Eye_decodes_authorized=0,gate_plant_seeds_reserved_unused=list(range(1150400000,1150400004)),gate_null_seeds_reserved_unused=list(range(1150450000,1150450004)),rows=[dict(codec=r['codec'],layer=r['layer'],gate='NOT_RUN',reason='PilotWALL') for r in rows]))
 clock('stage4_complete');checkpoint('stage4 owner rule per plant and gate authorization decision')
if __name__=='__main__':globals()[sys.argv[1]]()
