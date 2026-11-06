"""Fresh paid-bank puzzle pilots, gates and procedural output seals."""
from pb1147_source import *
from pb1147_nulls import strict_null,parent_exclusion

def protocol():
    clock('stage3_protocol_before');assert read(R/'CONTROLS1147.json')['status']=='PASS';assert read(R/'KNOWN_BANK1147.json')['status']=='PASS';assert len(read(R/'SOURCES1147.json')['books'])==6
    write(R/'POWER_PROTOCOL1147.json',dict(status='FROZEN_BEFORE_FRESH_PLANTS',rung_order=['R1','R2'],hosts=[d['id'] for d in DESIGNS],bank_model=pin(R/'BANKMODEL1147.json'),source='Exactownedpb1147_sourceverbatimwindowcontract;onekey/bookdraw,first2booksforpilot,last4forgate. Knownfork/mask/copygeometryandnoadjacentemitteddoublesaresourcepriors;noencoderusescopycoordinates.',seeds=dict(pilot_plants='1147100000+100*hostordinal+10*rungindex+case0..1',pilot_nulls='1147150000+100*hostordinal+10*rungindex+case0..3',gate_plants=list(range(1147400000,1147400004)),gate_nulls=list(range(1147450000,1147450004)),Eye_parent_nulls=list(range(1147300000,1147300004))),solver='ExactCP-SATjointbankanddials;AllDifferentbank,publicletterrankclock. R2B[0]=0exacttranslationgauge. Automaticsearch,oneworker,seed1147,firstlegalkey,noLMscore/cribs/sourcepriorsinsolver.',solver_seconds=60,standalone_cap_seconds=75,stop_rule='Perhost/rung:stopatfirstsolverWALLorinputgenerationfailure;remainingsealedpacketsareNOT_RUN_FIRST_WALL. No expanded study or ownergateforWALL.',horizon='Full1027forpilot. Hstar=1027onlyifbothunknownsolverplantcallsSATandatleast2of4strictnullcallsUNSAT. Shortestnullprefixnotrequired;mustbelawdifferentinside1027.',power_rule='FULL_POWERED:2/2plantscorrect>=1007of1027withliterallegalkeyequivalencecertificatesandall4nullsUNSAT. EXCLUSION_POWERED:bothunknownsolverplantsSATandatleast2/4nullsUNSATatHstar1027. OtherwiseWALL. Exactrequiredifprovedunique.',gate_rule='ForFULL_POWEREDroutesonly,R2first. Fourfreshplants/fourstrictnulls:>=3/4with>=1007correct,everyresiduallegalciphertext-equivalent,andexactreencryption;allnullsUNSAToremptyunreadableA27v3. Anycapfailsgate;failedgatesremainfailed.',null_law='Unchanged1084blockshufflewithalloriginaldetectedspans/borders,first49E1/W1,forkboundaries,histograms,nodoubleslocked;>=30changedcellsandglobalpatternchanged. Exactunknown-bankparent-sourcecyclecontradictionrequiredonplants;lawdiffersinsidetestedhorizon(new1844). Nooutputconditioning.',selection='Firstlegalkeywithoutlanguagechoice. Accuracyusesnamedalphabet;bankrelabellingaloneisnotrecovery. Residualcertificatesaretheactualtwolegalfullkeysreencryptingthesamect.',seal='Pushmodel/source/solver/budget/successprotocolbeforegeneration. Pushallinputhashesbeforestandalonesolver. Pushalloutputsbeforesparategradeopensanswers. Proceduralseparationinoneexecutor,noclaimofOSsecrecyorhumanblinding.',code=[pin(ROOT/'scripts'/n) for n in ['pb1147_common.py','pb1147_r0.py','pb1147_model.py','pb1147_consumer.py','pb1147_source.py','pb1147_campaign.py','pb1147_nulls.py','pb1147_detector.cpp','pb1147_readability.py']],owner_rule_sha256=read(R/'PINS1147.json')['owner_rule_sha256'],Eye_reads=0))
    checkpoint('stage3 freeze unknown-bank solver ladder source nulls budget and success rule')

def generate(stage):
    clock(('stage3' if stage=='pilot' else 'stage4')+'_generate_before');frozen(R/'POWER_PROTOCOL1147.json');books=read(R/'SOURCES1147.json')['books'];entries=[];failures=[]
    routes=[(d,rung) for rung in ['R1','R2'] for d in DESIGNS] if stage=='pilot' else [(next(d for d in DESIGNS if d['id']==r['host']),r['rung']) for r in read(R/'POWER1147.json')['rows'] if r['verdict']=='FULL_POWERED']
    if stage=='gate':routes.sort(key=lambda r:(-int(r[1][1]),r[0]['id']))
    for d,rung in routes:
        hi=next(i for i,x in enumerate(DESIGNS) if x['id']==d['id']);ri=int(rung[1]);parents={}
        for i in range(2 if stage=='pilot' else 4):
            seed=1147100000+100*hi+10*ri+i if stage=='pilot' else 1147400000+i;b=books[i if stage=='pilot' else i+2];key=draw(d,rung,seed);pt,prov=source(d,key,(ROOT/b['normalized']['path']).read_text(),seed)
            if pt is None:failures.append(dict(host=d['id'],rung=rung,kind='plant',case=i,seed=seed,reason=prov));continue
            ct=encode(d,key,pt);assert literal(d,key,pt)==ct and legal_key(d,rung,key) and parent_exclusion(d,pt,ct) is None;parents[i]=(ct,pt);base=f'{stage}_{d["id"]}_{rung}_plant{i}';ip=G/f'inputs/{base}.json';ap=G/f'answers/{base}.json';write(ip,dict(ciphertext=ct));write(ap,dict(key=key,plaintext=pt,seed=seed,book=b['book'],provenance=prov));entries.append(dict(host=d['id'],rung=rung,kind='plant',case=i,seed=seed,book=b['book'],input=pin(ip),answer=pin(ap)))
        for i in range(4):
            seed=1147150000+100*hi+10*ri+i if stage=='pilot' else 1147450000+i;pi=i%(2 if stage=='pilot' else 4)
            if pi not in parents:failures.append(dict(host=d['id'],rung=rung,kind='null',case=i,seed=seed,reason='MISSING_PARENT'));continue
            ct,pt=parents[pi]
            try:child,cert=strict_null(d,ct,seed,truth=pt)
            except RuntimeError as e:failures.append(dict(host=d['id'],rung=rung,kind='null',case=i,seed=seed,reason=str(e)));continue
            assert cert['parent_plaintext_exclusion']['all_banks_and_dials_excluded'];assert any(a!=b for r,s in zip(ct,child) for a,b in zip(r,s));base=f'{stage}_{d["id"]}_{rung}_null{i}';ip=G/f'inputs/{base}.json';cp=G/f'outputs/{base}_cert.json';write(ip,dict(ciphertext=child));write(cp,cert);entries.append(dict(host=d['id'],rung=rung,kind='null',case=i,seed=seed,parent_case=pi,input=pin(ip),certificate=pin(cp)))
    write(R/f'{stage.upper()}_INPUT_SEAL1147.json',dict(entries=entries,failures=failures,routes=[dict(host=d['id'],rung=rung) for d,rung in routes],protocol=pin(R/'POWER_PROTOCOL1147.json'),before_solving=True));checkpoint(stage+' seal all fresh paid-bank inputs before unknown solver')

def call(d,rung,inp,out,seconds=60,cap=75):
    tick=time.monotonic()
    try:subprocess.run([sys.executable,'-B',str(ROOT/'scripts/pb1147_consumer.py'),'--host',d['id'],'--rung',rung,'--input',str(inp),'--output',str(out),'--seconds',str(seconds)],capture_output=True,text=True,timeout=cap,check=True,cwd=ROOT);o=read(out)
    except subprocess.TimeoutExpired:o=dict(status='WALL',complete=False,reason='Ownedstandalonewatchdog');write(out,o)
    return dict(status=o['status'],seconds=time.monotonic()-tick,input=pin(inp),output=pin(out))

def run(stage):
    clock(('stage3' if stage=='pilot' else 'stage4')+'_solve_before');sp=R/f'{stage.upper()}_INPUT_SEAL1147.json';frozen(sp);seal=read(sp);rows=[];stopped={(f['host'],f['rung']) for f in seal['failures']}
    for row in seal['entries']:
        tag=(row['host'],row['rung']);d=next(x for x in DESIGNS if x['id']==row['host'])
        if tag in stopped:
            rows.append({k:row[k] for k in ['host','rung','kind','case']}|dict(call=dict(status='NOT_RUN_FIRST_WALL')));continue
        op=G/f'outputs/{stage}_{d["id"]}_{row["rung"]}_{row["kind"]}{row["case"]}.json';c=call(d,row['rung'],ROOT/row['input']['path'],op);rows.append({k:row[k] for k in ['host','rung','kind','case']}|dict(call=c));print(stage,row['host'],row['rung'],row['kind'],row['case'],c['status'],round(c['seconds'],2),flush=True)
        if c['status']=='WALL':stopped.add(tag)
    write(R/f'{stage.upper()}_OUTPUT_SEAL1147.json',dict(rows=rows,stopped=[dict(host=h,rung=r) for h,r in sorted(stopped)],all_outputs_before_grading=True));checkpoint(stage+' seal unknown-bank solver outputs before grading')

def grade(stage):
    from pb1147_readability import features,independent_features
    clock(('stage3' if stage=='pilot' else 'stage4')+'_grade_before');frozen(R/f'{stage.upper()}_OUTPUT_SEAL1147.json');seal=read(R/f'{stage.upper()}_INPUT_SEAL1147.json');outputs=read(R/f'{stage.upper()}_OUTPUT_SEAL1147.json')['rows'];rows=[]
    for route in seal['routes']:
        d=next(x for x in DESIGNS if x['id']==route['host']);rung=route['rung'];plants=[];nulls=[]
        for ent in [e for e in seal['entries'] if all(e[k]==route[k] for k in ['host','rung'])]:
            c=next(o['call'] for o in outputs if all(o[k]==ent[k] for k in ['host','rung','kind','case']));o=read(ROOT/c['output']['path']) if 'output' in c else dict(status=c['status']);ct=read(ROOT/ent['input']['path'])['ciphertext']
            if ent['kind']=='plant':
                a=read(ROOT/ent['answer']['path']);assert legal_key(d,rung,a['key']) and literal(d,a['key'],a['plaintext'])==ct
                sr=o['status']=='SAT' and legal_key(d,rung,o['key']) and literal(d,o['key'],o['plaintext'])==ct;correct=sum(x==y for r,s in zip(a['plaintext'],o.get('plaintext',[])) for x,y in zip(r,s)) if o['status']=='SAT' else None;residual=[dict(body=b,clock=t,planted=x,selected=y) for b,(r,s) in enumerate(zip(a['plaintext'],o.get('plaintext',[]))) for t,(x,y) in enumerate(zip(r,s)) if x!=y];plants.append(dict(case=ent['case'],seed=ent['seed'],status=o['status'],correct=correct,total=1027,success=sr and correct>=1007,equivalence_certified=sr,residuals=residual,truth_legal=True,exact=correct==1027,certificate_output=c.get('output'),planted_key_commitment=ent['answer']))
            else:
                cert=read(ROOT/ent['certificate']['path']);assert cert['parent_plaintext_exclusion']['all_banks_and_dials_excluded'];score=None;readable=None
                if o['status']=='UNSAT':readable=False
                if o['status']=='SAT':
                    assert legal_key(d,rung,o['key']) and literal(d,o['key'],o['plaintext'])==ct;score=features(o['plaintext']);ind=independent_features(o['plaintext']);assert all(abs(score[k]-ind[k])<1e-7 for k in score);readable=score['accepted_v3']
                nulls.append(dict(case=ent['case'],seed=ent['seed'],status=o['status'],readable=readable,A27_v3=score,law_differs_inside_Hstar=True,changed_cells=cert['changes']))
        failures=[f for f in seal['failures'] if all(f[k]==route[k] for k in ['host','rung'])];successes=sum(p['success'] for p in plants);legal=len(plants)==(2 if stage=='pilot' else 4) and all(p['status']=='SAT' for p in plants);unsat=sum(n['status']=='UNSAT' for n in nulls);allquiet=len(nulls)==4 and all(n['readable'] is False for n in nulls)
        if stage=='pilot':verdict='WALL' if failures or len(plants)!=2 or len(nulls)!=4 or any(x['status'] in ['WALL','NOT_RUN_FIRST_WALL'] for x in plants+nulls) else 'FULL_POWERED' if successes==2 and unsat==4 else 'EXCLUSION_POWERED' if legal and unsat>=2 else 'WALL'
        else:verdict='GATE_PASS' if not failures and len(plants)==4 and successes>=3 and allquiet else 'GATE_FAIL'
        rows.append(dict(**route,verdict=verdict,successes=successes,plants=plants,nulls=nulls,Hstar=1027 if legal and unsat>=2 else None,failures=failures))
    path=R/('POWER1147.json' if stage=='pilot' else 'OWNER_GATE1147.json');write(path,dict(stage=stage,rows=rows,outputs_sealed_before_grading=True));clock(('stage3' if stage=='pilot' else 'stage4')+'_complete',verdicts=dict(collections.Counter(r['verdict'] for r in rows)));checkpoint(stage+' grade paid-bank recovery and nulls without regrading walls')
if __name__=='__main__':
    if sys.argv[1]=='protocol':protocol()
    else:globals()[sys.argv[1]](sys.argv[2])
