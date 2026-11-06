"""Sealed fresh chained puzzle recovery and paired reset identification."""
from ck1144_sources import *
from ck1144_solver import solve,prefix
from ck1144_nulls import strict_null,prepare as prepare_null

def protocol():
 from ck1144_readability import prepare
 clock('stage3_protocol_before');prepare_null();prepare();selected=read(R/'KILL_TABLE1144.json')['selected'];assert selected
 write(R/'POWER_PROTOCOL1144.json',dict(status='FROZEN_BEFORE_PLANTS',selected=selected,host=HOSTS[0],source_contract=pin(R/'SOURCE_CONTRACT1144.json'),source='Unchanged reset-window constructor, then chained encryption without carry-specific redraw. Full carried quantities are active and reported; every plant must reproduce36forks and49mask.',key_law='One uniform49dialkey draw per seed. No rekey or recovery conditioning.',pilot_seeds=list(range(1144100000,1144100004)),pilot_null_seeds=list(range(1144150000,1144150004)),gate_seeds=list(range(1144400000,1144400004)),gate_null_seeds=list(range(1144450000,1144450004)),Eye_parent_null_seeds=list(range(1144300000,1144300004)),books=pin(R/'SOURCES1144.json'),solver='Standalone ck1144_solver.py receives ciphertext,host,variant only. Exact domains and lexicographically smallest complete key; no language/source constraint. First-body paid keys remain fully unknown.',call_cap_seconds=10,selection='Lexicographic complete49dialkey.',pilot_rule='FULL_POWERED: >=3/4plants>=1007/1027correct, both planted and selected literalre-encryptions certify every residual, exact for uniqueplaintext, all4nullscompleteEMPTY. EXCLUSION_POWERED:4/4plantsSAT,4/4nullsUNSAT and settledHstar; otherwiseWALL.',owner_gate_rule='Atleast3/4freshplants>=98percent with every residual ciphertext-equivalent under legal keys and all fullpacket reencryption exact; unique plaintext requires exact. All4strictnullsEMPTY, hence not readable. No gate if pilot not FULL_POWERED.',Hstar='Maximum of four null shortest flattened prefix deaths when allfour areUNSAT. Every child must differ from its parent at or beforeHstar. Pilotnullhorizon is frozen before Eye.',reset_arm='Same key/source is also encrypted by RESET. Independently run both RESET and chained solvers on both packet types, with neither answer. Separate iff both correctmembershipSAT and both wrongmembershipsUNSAT in eachcase. Ambiguous memberships explicitly reported.',seal='Inputsealcommit/push before standalone calls; outputsealcommit/push before separate grade reads answers. Procedural separation only, no OSisolation or independenthuman claim.',owner_rule_sha256=read(R/'PINS1144.json')['owner_rule_sha256'],runtime=[pin(ROOT/'scripts'/n) for n in ['ck1144_models.py','ck1144_solver.py','ck1144_sources.py','ck1144_nulls.py','ck1144_campaign.py']],Eye_reads=0))
 checkpoint('stage3 freeze four-case power paired-reset arm and strict nulls')

def generate(stage):
 clock(('stage3' if stage=='pilot' else 'stage4')+'_generate_before');frozen(R/'POWER_PROTOCOL1144.json');prepare_null();selected=read(R/'POWER_PROTOCOL1144.json')['selected']
 if stage=='gate':selected=[r['variant'] for r in read(R/'POWER1144.json')['rows'] if r['verdict']=='FULL_POWERED']
 entries=[];books=read(R/'SOURCES1144.json')['books'];d=descriptor(HOSTS[0])
 for v in selected:
  parents=[]
  for i in range(4):
   seed=(1144100000 if stage=='pilot' else 1144400000)+i;book=books[i if stage=='pilot' else i+4];key=key_draw(HOSTS[0],seed);pt,prov=source_reset(M96['DESIGNS'][0],key,(ROOT/book['normalized']['path']).read_text(),seed);assert pt is not None,prov
   ct,tr=encode(d,v,key,pt,True);assert literal(d,v,key,pt)==ct and tree_ok(ct);parents.append((ct,pt));base=f'{stage}_{v}_plant{i}';ip=G/f'inputs/{base}.json';ap=G/f'answers/{base}.json';write(ip,dict(ciphertext=ct));write(ap,dict(seed=seed,book=book['book'],key=key,plaintext=pt,source=prov,trace=tr));entries.append(dict(variant=v,kind='plant',case=i,seed=seed,book=book['book'],input=pin(ip),answer=pin(ap),active_carries=sum(x['cut']%83!=0 for x in tr[1:]),tree_forks=36,mask49=True))
   if stage=='pilot':
    reset=encode(d,'RESET',key,pt);rp=G/f'inputs/pilot_{v}_reset{i}.json';write(rp,dict(ciphertext=reset));entries.append(dict(variant=v,kind='reset',case=i,seed=seed,book=book['book'],input=pin(rp),answer=pin(ap)))
  for i,(ct,pt) in enumerate(parents):
   seed=(1144150000 if stage=='pilot' else 1144450000)+i;child,cert=strict_null(d,v,ct,seed,truth=pt);assert cert['all83parent_resets_excluded'];ip=G/f'inputs/{stage}_{v}_null{i}.json';cp=G/f'outputs/{stage}_{v}_null{i}_certificate.json';write(ip,dict(ciphertext=child));write(cp,cert);entries.append(dict(variant=v,kind='null',case=i,seed=seed,parent=i,input=pin(ip),certificate=pin(cp)))
 write(R/f'{stage.upper()}_INPUT_SEAL1144.json',dict(stage=stage,entries=entries,before_any_solver_calls=True,protocol=pin(R/'POWER_PROTOCOL1144.json')));checkpoint(stage+' seal fresh inputs before unknown-key solver')

def call(v,inp,out):
 tick=time.monotonic()
 try:
  subprocess.run([sys.executable,'-B',str(ROOT/'scripts/ck1144_solver.py'),'--variant',v,'--input',str(inp),'--output',str(out)],capture_output=True,text=True,check=True,timeout=10);o=read(out)
 except subprocess.TimeoutExpired:o=dict(status='UNKNOWN_TIME',complete=False);write(out,o)
 return dict(status=o['status'],complete=o['complete'],seconds=time.monotonic()-tick,input=pin(inp),output=pin(out))

def run(stage):
 clock(('stage3' if stage=='pilot' else 'stage4')+'_solve_before');path=R/f'{stage.upper()}_INPUT_SEAL1144.json';frozen(path);rows=[]
 for r in read(path)['entries']:
  variants=[r['variant'],'RESET'] if stage=='pilot' and r['kind'] in ['plant','reset'] else [r['variant']]
  for v in variants:
   op=G/f'outputs/{stage}_{r["variant"]}_{r["kind"]}{r["case"]}_as_{v}.json';c=call(v,ROOT/r['input']['path'],op);rows.append(dict(variant=r['variant'],solver_variant=v,kind=r['kind'],case=r['case'],call=c));print(stage,r['kind'],r['case'],'as',v,c['status'],flush=True)
 write(R/f'{stage.upper()}_OUTPUT_SEAL1144.json',dict(stage=stage,rows=rows,all_outputs_before_answers=True));checkpoint(stage+' seal all solver outputs before answer grading')

def grade(stage):
 from ck1144_readability import features,independent_features
 clock(('stage3' if stage=='pilot' else 'stage4')+'_grade_before');frozen(R/f'{stage.upper()}_OUTPUT_SEAL1144.json');ins=read(R/f'{stage.upper()}_INPUT_SEAL1144.json')['entries'];outs=read(R/f'{stage.upper()}_OUTPUT_SEAL1144.json')['rows'];rows=[];d=descriptor(HOSTS[0])
 for v in sorted({r['variant'] for r in ins}):
  ps=[];ns=[];arm=[]
  for r in [x for x in ins if x['variant']==v]:
   orec=next(x for x in outs if x['variant']==v and x['solver_variant']==v and x['kind']==r['kind'] and x['case']==r['case']);o=read(ROOT/orec['call']['output']['path']);ct=read(ROOT/r['input']['path'])['ciphertext']
   if r['kind']=='plant':
    a=read(ROOT/r['answer']['path']);pl=literal(d,v,a['key'],a['plaintext'])==ct;sl=o['status']=='SAT' and literal(d,v,o['key'],o['plaintext'])==ct;correct=sum(x==y for rr,ss in zip(a['plaintext'],o.get('plaintext',[])) for x,y in zip(rr,ss));res=[dict(body=b,clock=t,planted=x,selected=y) for b,(rr,ss) in enumerate(zip(a['plaintext'],o.get('plaintext',[]))) for t,(x,y) in enumerate(zip(rr,ss)) if x!=y];success=bool(correct>=1007 and pl and sl and (not o.get('unique') or correct==1027))
    ps.append(dict(case=r['case'],seed=r['seed'],book=r['book'],status=o['status'],correct=correct,total=1027,exact=correct==1027,unique=o.get('unique'),key_count=o.get('key_count'),equivalence_certified=pl and sl,success=success,residuals=res,active_carries=r['active_carries'],selected_literal_reencrypts=sl,planted_literal_reencrypts=pl))
   elif r['kind']=='null':
    if o['status']=='SAT':
     assert literal(d,v,o['key'],o['plaintext'])==ct;a=features(o['plaintext']);b=independent_features(o['plaintext']);assert all(abs(a[k]-b[k])<1e-7 for k in a);readable=a['accepted_v3']
    else:a=None;readable=False if o['status']=='UNSAT' else None
    h=o.get('first_death');parent=next(x for x in ins if x['variant']==v and x['kind']=='plant' and x['case']==r['parent']);pct=read(ROOT/parent['input']['path'])['ciphertext'];changed=next(i+1 for i,(a,b) in enumerate(zip(sum(ct,[]),sum(pct,[]))) if a!=b)
    ns.append(dict(case=r['case'],seed=r['seed'],status=o['status'],readable=readable,A27_v3=a,first_death=h,first_changed_flattened_cell=changed,changed_before_death=bool(h and changed<=h)))
  if stage=='pilot':
   for i in range(4):
    table={}
    for kind in ['plant','reset']:
     for sv in [v,'RESET']:
      c=next(x['call'] for x in outs if x['variant']==v and x['kind']==kind and x['case']==i and x['solver_variant']==sv);table[kind+'_as_'+sv]=c['status']
    separate=table['plant_as_'+v]=='SAT' and table['reset_as_RESET']=='SAT' and table['plant_as_RESET']=='UNSAT' and table['reset_as_'+v]=='UNSAT';arm.append(dict(case=i,memberships=table,separates=separate))
  successes=sum(x['success'] for x in ps);empty=all(x['status']=='UNSAT' for x in ns);exclusion=all(x['status']=='SAT' for x in ps) and empty and all(x['changed_before_death'] for x in ns);H=max(x['first_death'] for x in ns) if exclusion else None
  verdict=('FULL_POWERED' if successes>=3 and empty else 'EXCLUSION_POWERED' if exclusion else 'WALL') if stage=='pilot' else ('GATE_PASS' if successes>=3 and empty else 'GATE_FAIL')
  rows.append(dict(variant=v,host=HOSTS[0],verdict=verdict,successes=successes,plants=ps,nulls=ns,Hstar=H,exclusion_powered=exclusion,reset_arm=arm,separated_cases=sum(x['separates'] for x in arm)))
 write(R/('POWER1144.json' if stage=='pilot' else 'OWNER_GATE1144.json'),dict(stage=stage,rows=rows,fully_unknown_key=True,outputs_sealed_before_grade=True));clock(('stage3' if stage=='pilot' else 'stage4')+'_complete',verdicts=[r['verdict'] for r in rows]);checkpoint(stage+' grade sealed recoveries equivalence and reset identification')
if __name__=='__main__':
 if sys.argv[1]=='protocol':protocol()
 else:globals()[sys.argv[1]](sys.argv[2])
