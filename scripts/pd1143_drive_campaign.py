"""Fresh synthetic power and owner gate with sealed standalone outputs."""
from pd1143_drive_source import *
from pd1143_power_solver import shortest_death_power as shortest_death
from pd1143_drive_nulls import strict_null,prepare as prepare_null,parent_exclusion
def frozen(path):
    rel=str(path.relative_to(ROOT));assert subprocess.check_output(['git','show','HEAD:'+rel],cwd=ROOT)==path.read_bytes(),f'UNCOMMITTED_FREEZE:{rel}'
def protocol():
    from pd1143_readability import prepare
    clock('stage3_protocol_before');prepare_null();prepare();assert read(R/'CONTROLS_DRIVE1143.json')['status']=='PASS'
    selected=read(R/'KILL_TABLE_AUTO_DRIVE1143.json')['selected']
    write(R/'POWER_PROTOCOL_DRIVE1143.json',dict(status='FROZEN_BEFORE_FRESH_PLANTS',selected=selected,source='Exactlypd1143_drive_source.py; one book/keyseed, verbatimwindowsconditionedonlyonpublishedopening/copygeometryandnoadjacentdouble. No whole-source/key redraw or recovery-dependent eligibility.',source_allocation='SOURCES1143 books0/1pilot,2..5freshgate; cases are paired across designs, not independent book cohorts.',solver='Complete per-dial intersections for C/E; exact CP-SAT for P with one thread and9seconds measured wall; first legal deterministic automatic-search key for P. Standalone process receives ciphertext and design ID only, no answers. No language pruning or naming fit.',random_calibration='64iidand64fork/mask-conditionedpacketsperHstarbeforeEye; PautoCP1secondcalibrationcapplusmodelconstruction; exactopeningprecheck; unresolvedtruthreportedwithSAT/UNSATbounds, neveras0rate. Actualpilot/gate/Eyepowercallsretain9seconds/10secondstandalonecap.',call_cap_seconds=10,selection='C/Elexicographicallysmallestkey;Pfirstautomaticsearchlegalkey;allwithoutlanguagechoice. SELECTOR1076pinnedbutunused.',pilot_seeds='1143100000+100*catalogueindex+case(0,1)',pilot_null_seeds='1143150000+100*catalogueindex+case(0..3)',gate_seeds=list(range(1143400000,1143400004)),gate_null_seeds=list(range(1143450000,1143450004)),Eye_null_seeds=list(range(1143300000,1143300004)),power_rule='FULL_POWEREDifbothplants>=98percentwithliteralcertifiedequivalentresidualsandall4selectednulloutputsUNSATorempty; exactifplaintextunique. EXCLUSION_POWEREDifbothplantsSATand>=2/4nullsUNSATatsettledHstar<=1027;otherwiseWALL.',Hstar='Largest exact shortest flattened-prefix null death; if a shortest-prefix auxiliary search hits its10secondtotalwall but the full null was already provenUNSAT, use the fully tested1027horizon instead. >=2/4fullysettledUNSATnulls required; a solver cap itself is neverUNSAT.',owner_rule=read(R/'PINS1143.json')['owner_rule'],owner_gate='ForFULL_POWEREDonly,4freshplantsand4strictnulls; >=3/4same98percentpluscertifiedequivalencepasses, exactforuniqueplaintext; no readable selectednull.',seal='Inputcommit/pushbeforestandalonesolve. Every outputcommit/pushbeforea separate grade invocation opens answers. One executor procedural separation, no OSisolation or independenthuman claim.',code=[pin(p) for p in (ROOT/'scripts').glob('pd1143_*.py')],generation_failure_rule='No redraw or replacement. Any missingplant/strictnull from the frozen finite generator forcespilotWALL orGATE_FAIL; retain everyfailure. A scientific control failure is notcipherUNSAT.',Eye_payload_reads=0))
    checkpoint('stage3 freeze unknown-key power source null and success protocol')
def generate(stage):
    clock(('stage3' if stage=='pilot' else 'stage4')+'_generate_before');frozen(R/'POWER_PROTOCOL_DRIVE1143.json');prepare_null();books=read(R/'SOURCES1143.json')['books'];selected=read(R/'POWER_PROTOCOL_DRIVE1143.json')['selected']
    if stage=='gate':selected=[r['design'] for r in read(R/'POWER_DRIVE1143.json')['rows'] if r['verdict']=='FULL_POWERED']
    entries=[];failures=[]
    for name in selected:
        d=next(x for x in DESIGNS if x['id']==name);parents={}
        for i in range(2 if stage=='pilot' else 4):
            seed=1143100000+100*d['index']+i if stage=='pilot' else 1143400000+i;b=books[i if stage=='pilot' else i+2];key=key_draw(d,seed);corpus=(ROOT/b['normalized']['path']).read_text();pt,prov=source(d,key,corpus,seed)
            if pt is None:
                failures.append(dict(design=name,kind='plant_source_generation_failure',case=i,seed=seed,provenance=prov));continue
            ct=encode(d,key,pt);assert literal(d,key,pt)==ct;parents[i]=(ct,pt);base=f'{stage}_{name}_plant{i}';ip=G/f'inputs/{base}.json';ap=G/f'answers/{base}.json';write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,key=key,seed=seed,book=b['book'],provenance=prov));entries.append(dict(design=name,kind='plant',case=i,seed=seed,book=b['book'],input=pin(ip),answer=pin(ap)))
        for i in range(4):
            seed=1143150000+100*d['index']+i if stage=='pilot' else 1143450000+i;parent_case=i%(2 if stage=='pilot' else 4)
            if parent_case not in parents:
                failures.append(dict(design=name,kind='missing_null_parent',case=i,seed=seed));continue
            ct,truth=parents[parent_case]
            try:child,cert=strict_null(d,ct,seed,truth=truth)
            except RuntimeError as error:
                if str(error)!='Frozen10000block-null attempts exhausted':raise
                failures.append(dict(design=name,kind='frozen_strict_null_generation_exhausted',case=i,seed=seed,error=str(error)));continue
            base=f'{stage}_{name}_null{i}';ip=G/f'inputs/{base}.json';cp=G/f'outputs/{base}_certificate.json';write(ip,dict(ciphertext=child));write(cp,cert);assert cert['all83parent_resets_excluded'];entries.append(dict(design=name,kind='null',case=i,seed=seed,parent=parent_case,input=pin(ip),certificate=pin(cp)))
    write(R/f'{stage.upper()}_INPUT_SEAL_DRIVE1143.json',dict(stage=stage,entries=entries,generation_failures=failures,source_freeze=pin(R/'POWER_PROTOCOL_DRIVE1143.json'),before_solving=True))
    checkpoint(stage+' seal fresh inputs before unknown-key solver')
def call(d,inp,out):
    tick=time.monotonic()
    try:
        p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/pd1143_drive_consumer.py'),'--design',d['id'],'--input',str(inp),'--output',str(out)],capture_output=True,text=True,timeout=10,check=True,cwd=ROOT)
        obj=read(out)
    except subprocess.TimeoutExpired:
        obj=dict(status='UNKNOWN_TIME',complete=False);write(out,obj)
    return dict(status=obj['status'],seconds=time.monotonic()-tick,input=pin(inp),output=pin(out),complete=obj['complete'])
def run(stage):
    clock(('stage3' if stage=='pilot' else 'stage4')+'_solve_before');ip=R/f'{stage.upper()}_INPUT_SEAL_DRIVE1143.json';frozen(ip);rows=[]
    for row in read(ip)['entries']:
        d=next(x for x in DESIGNS if x['id']==row['design']);op=G/f'outputs/{stage}_{d["id"]}_{row["kind"]}{row["case"]}.json';c=call(d,ROOT/row['input']['path'],op);rows.append({k:row[k] for k in ['design','kind','case']}|dict(call=c));print(stage,d['id'],row['kind'],row['case'],c['status'],flush=True)
    write(R/f'{stage.upper()}_OUTPUT_SEAL_DRIVE1143.json',dict(stage=stage,rows=rows,all_outputs_before_answers=True))
    checkpoint(stage+' seal all solver outputs before grading')
def grade(stage):
    from pd1143_readability import features,independent_features
    clock(('stage3' if stage=='pilot' else 'stage4')+'_grade_before');op=R/f'{stage.upper()}_OUTPUT_SEAL_DRIVE1143.json';frozen(op);outs=read(op)['rows'];seal=read(R/f'{stage.upper()}_INPUT_SEAL_DRIVE1143.json');ins=seal['entries'];names=(read(R/'POWER_PROTOCOL_DRIVE1143.json')['selected'] if stage=='pilot' else [r['design'] for r in read(R/'POWER_DRIVE1143.json')['rows'] if r['verdict']=='FULL_POWERED']);rows=[]
    for name in names:
        d=next(x for x in DESIGNS if x['id']==name);plants=[];nulls=[]
        for row in [r for r in ins if r['design']==name]:
            c=next(r['call'] for r in outs if all(r[k]==row[k] for k in ['design','kind','case']));o=read(ROOT/c['output']['path']);ct=read(ROOT/row['input']['path'])['ciphertext']
            if row['kind']=='plant':
                ans=read(ROOT/row['answer']['path']);tr=literal(d,ans['key'],ans['plaintext'])==ct;sr=o['status']=='SAT' and literal(d,o['key'],o['plaintext'])==ct;correct=sum(a==b for r,s in zip(ans['plaintext'],o.get('plaintext',[])) for a,b in zip(r,s));equiv=tr and sr;residual=[dict(body=b,clock=t,planted=a,selected=z) for b,(r,s) in enumerate(zip(ans['plaintext'],o.get('plaintext',[]))) for t,(a,z) in enumerate(zip(r,s)) if a!=z];success=correct>=1007 and equiv and (not o['unique'] or correct==1027) if o['status']=='SAT' else False
                plants.append(dict(case=row['case'],seed=row['seed'],book=row['book'],status=o['status'],key_count=o.get('key_count'),unique=o.get('unique'),correct=correct,total=1027,exact=correct==1027,equivalence_certified=equiv,residuals=residual,success=success,independent_literal_reencrypts=sr and tr))
            else:
                if o['status']=='SAT':
                    assert literal(d,o['key'],o['plaintext'])==ct;a=features(o['plaintext']);b=independent_features(o['plaintext']);assert all(abs(a[k]-b[k])<1e-7 for k in a);readable=a['accepted_v3']
                else:a=None;readable=False if o['status']=='UNSAT' else None
                nulls.append(dict(case=row['case'],seed=row['seed'],status=o['status'],readable=readable,A27_v3=a,first_unsat_flattened_horizon=shortest_death(d,ct) if o['status']=='UNSAT' else None))
        allquiet=all(n['readable'] is False for n in nulls);successes=sum(p['success'] for p in plants);unsat=[n['first_unsat_flattened_horizon'] or 1027 for n in nulls if n['status']=='UNSAT']
        if stage=='pilot':verdict='WALL' if len(plants)!=2 or len(nulls)!=4 else 'FULL_POWERED' if successes==2 and all(n['status']=='UNSAT' for n in nulls) else 'EXCLUSION_POWERED' if all(p['status']=='SAT' for p in plants) and len(unsat)>=2 else 'WALL'
        else:verdict='GATE_FAIL' if len(plants)!=4 or len(nulls)!=4 else 'GATE_PASS' if successes>=3 and allquiet else 'GATE_FAIL'
        rows.append(dict(design=name,generation_failures=[f for f in seal.get('generation_failures',[]) if f['design']==name],verdict=verdict,successes=successes,plants=plants,nulls=nulls,Hstar=max(unsat) if len(unsat)>=2 else None))
    write(R/('POWER_DRIVE1143.json' if stage=='pilot' else 'OWNER_GATE_DRIVE1143.json'),dict(stage=stage,rows=rows,fully_unknown_key=True,outputs_sealed_before_grading=True,no_recovery_redraw=True))
    clock(('stage3' if stage=='pilot' else 'stage4')+'_complete',verdicts=dict(collections.Counter(r['verdict'] for r in rows)))
    checkpoint(stage+' grade sealed recoveries and certified residuals')
if __name__=='__main__':
    if sys.argv[1]=='protocol':protocol()
    else:globals()[sys.argv[1]](sys.argv[2])
