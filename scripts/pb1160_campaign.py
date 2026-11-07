"""Prospective PBANK2 synthetic ladder, output seals, and weaker crib gates."""
from pb1160_solver import *
from pb1160_source import source
from pb1160_nulls import strict_null,parent_exclusion
LADDERS=['D','C49','C24','C12','CO']

def protocol():
    assert read(R/'ALGEBRA1160.json')['status']=='PASS';assert read(R/'FULLKEY_CONTROLS1160.json')['status']=='PASS';assert read(R/'SUPPORT_CONTROLS1160.json')['status']=='PASS'
    files=['pb1160_common.py','pb1160_model.py','pb1160_legacy.py','pb1160_native.py','pb1160_solver.cpp','pb1160_cp.py','pb1160_solver.py','pb1160_source.py','pb1160_nulls.py','pb1160_detector.cpp','pb1160_readability.py','pb1160_campaign.py']
    write(R/'PROTOCOL1160.json',dict(status='FROZEN_BEFORE_PILOT_GENERATION',hosts=DESIGNS,ladders=LADDERS,bank_order='R2first;R1onlywhereR2first-plantWALL. Stop remaining calls in a host/bank/rung on first CAPPED; always try next declared rung.',full_powered='Both2plants>=1007/1027andboth2matchednullsUNSATorcompleteunreadablev3;allreturnslegalandliteralreencrypted. Residuals certified by actual planted/selected legal keys on identical ciphertext. Named-letter accuracy. Unique text still requires exact.',gate='For each host choose most ciphertext-only FULL_POWERED rung: CO,C12,C24,C49,D. D alone is supplied-component power, not a ciphertext/opening-crib gate. Fresh4plants/4nulls under same frozen settings;>=3of4>=1007/1027withresiduallegalkeycertificates,allnullscompleteunreadable. Opening crib gate is explicitly weaker.',seeds=read(R/'RESERVATIONS1160.json'),source=pin(ROOT/'scripts/pb1160_source.py'),books=pin(R/'SOURCES1160.json'),plant_rule='Same unchanged1147verbatimwindow source and no-double contract. One key/book draw. Pilotbooks2/3;gatebooks4..7. Same case seeds across hosts and bank models; not independent between related routes. R2keys canonicalizedB0=0beforeciphertext generation;Dsupplies exactly those canonical dials. No pilot answer passed to CO solver. Cribs are firstC named letters per body, even when bodies differ; matched null gets parent crib and parent canonical D only for D.',null_rule='Unchangedstrict1084copy-preservingbuilder;>=30changedcells,histograms/forks/E1W1mask/nodoubles anddetectedspans/borderspreserved;fullparent-source modular contradiction evenwithoutbankinjectivity. Nulls are correlated controls.',solver='Exact native modular graph, bank-site GAC, named-rank phase GAC and injective Hall test; CO uses opening support-union search with common translation quotient, then exact named completion. Native uses80%of(seconds-10);CP-SAT is completion/fallback in remaining(seconds-10),oneworker,seed1160,max_memory5500MiB;remaining<=8secondsfor2legalpair-swap calibration4gram naming passes. Whole call parent watch cap at requestedseconds. Timeout=CAPPED,neverUNSAT.',language=pin(R/'LANGUAGE1160.json'),readability=pin(R/'READABILITY1160.json'),rung_seconds=600,R2_CO_plant0_seconds=900,controls_seconds=120,control_cap_policy='One600secondrerunornextencoding;wrongverdictFAILED_CONTROL. A control cap is not a scientific rejection.',stage2_deadline_awake_seconds=7500,stage3_deadline_awake_seconds=8700,stage4_seconds=2700,stage4_Eye_seconds=600,stage4_null_seconds=60,stage4_random_seconds=30,stage4_random_counts=dict(iid=8,opening_conditioned=8),first_death='Onlyifstage4timeremains;fullfirstthenprovedendpointbinarysearch;CAPPEDdoesnotupdateendpoint. ExactdeathrequiresSAT(d-1)andUNSAT(d).',seal='Allprospectiveprotocol/inputs/outputs pushed at boundaries;gradeonlyafteroutputsealpush. Procedural separation in one executor; no OS secrecy or independent-human blinding.',files=[pin(ROOT/'scripts'/p) for p in files],Eye_imports=0))
    checkpoint('stage1 algebra controls counting and frozen ladder protocol')

def generate(stage):
    frozen(R/'PROTOCOL1160.json');books=read(R/'SOURCES1160.json')['books'];entries=[];failures=[]
    if stage=='pilot':routes=[dict(host=d['id'],bank_rung=r) for d in DESIGNS for r in ['R2','R1']]
    else:routes=read(R/'GATE_PROTOCOL1160.json')['routes']
    for route in routes:
        d=next(d for d in DESIGNS if d['id']==route['host']);rung=route['bank_rung'];parents={}
        for i in range(2 if stage=='pilot' else 4):
            seed=(1160100000 if stage=='pilot' else 1160400000)+i;book=books[i+(2 if stage=='pilot' else 4)];key=draw(d,rung,seed)
            if rung=='R2':
                c=key['bank'][0];key=dict(bank=[(x-c)%83 for x in key['bank']],dials=[(x+c)%83 for x in key['dials']])
            pt,prov=source(d,key,(ROOT/book['normalized']['path']).read_text(),seed);assert pt is not None,prov;ct=encode(d,key,pt);assert literal(d,key,pt)==ct and legal_key(d,rung,key);parents[i]=(ct,pt,key);base=f'{stage}_{d["id"]}_{rung}_plant{i}';ip=G/f'inputs/{base}.json';ap=G/f'answers/{base}.json';write(ip,dict(ciphertext=ct));write(ap,dict(key=key,plaintext=pt,seed=seed,book=book['book'],provenance=prov));entries.append(dict(**route,kind='plant',case=i,seed=seed,book=book['book'],input=pin(ip),answer=pin(ap)))
            # Public auxiliary inputs are written during generation and frozen;
            # the consumer never reads the answer file.
            aux=G/f'inputs/{base}_aux.json';write(aux,dict(D=key['dials'],C49=[r[:49] for r in pt],C24=[r[:24] for r in pt],C12=[r[:12] for r in pt]));entries[-1]['aux']=pin(aux)
        for i in range(2 if stage=='pilot' else 4):
            seed=(1160150000 if stage=='pilot' else 1160450000)+i;ct,pt,key=parents[i];childct,cert=strict_null(d,ct,seed,truth=pt);assert cert['parent_plaintext_exclusion']['all_banks_and_dials_excluded'];base=f'{stage}_{d["id"]}_{rung}_null{i}';ip=G/f'inputs/{base}.json';cp=G/f'outputs/{base}_cert.json';write(ip,dict(ciphertext=childct));write(cp,cert);aux=next(e['aux'] for e in entries if e['kind']=='plant' and e['case']==i and e['host']==d['id'] and e['bank_rung']==rung);entries.append(dict(**route,kind='null',case=i,seed=seed,input=pin(ip),certificate=pin(cp),aux=aux))
    write(R/f'{stage.upper()}_INPUT_SEAL1160.json',dict(entries=entries,failures=failures,before_solving=True,protocol=pin(R/'PROTOCOL1160.json')));checkpoint(stage+' all ciphertext and permitted auxiliary input commitments before solving')

def call(d,rung,ct,tag,seconds,crib=None,dials=None,support=False):
    ip=G/f'inputs/{tag}_call.json';op=G/f'outputs/{tag}.json';write(ip,dict(design=d,bank_rung=rung,ciphertext=ct,tag=tag,seconds=seconds,crib=crib,dials=dials,support=support))
    # The outer foreground parent times the complete serial native/CP/naming call.
    # Native subcalls have their own tighter watchdogs and exit before fallback.
    c=child([sys.executable,'-B','scripts/pb1160_solver.py',str(ip),str(op)],seconds,G/f'outputs/{tag}_controller.log')
    if c['returncode']==0 and op.exists():o=read(op)
    else:o=dict(status='CAPPED' if c['outer_capped'] or c['returncode']==71 else 'ERROR',reason='Wholecallwatchdogorchildfailure',call=c);write(op,o)
    return dict(status=o['status'],seconds=c['seconds'],input=pin(ip),output=pin(op),call=c)

def run(stage):
    processes('stage2_ladder' if stage=='pilot' else 'stage3_gate');clock('stage2_before' if stage=='pilot' else 'stage3_before');seal=read(R/f'{stage.upper()}_INPUT_SEAL1160.json');frozen(R/f'{stage.upper()}_INPUT_SEAL1160.json');rows=[]
    if stage=='pilot':routes=[dict(host=d['id'],ladder=l,bank_rung='R2') for l in LADDERS for d in DESIGNS]
    else:routes=read(R/'GATE_PROTOCOL1160.json')['routes']
    deadline=START.timestamp()+(7500 if stage=='pilot' else 8700)
    for route in routes:
        d=next(d for d in DESIGNS if d['id']==route['host']);ladder=route['ladder'];banks=[route['bank_rung']];bankat=0
        while bankat<len(banks):
            rung=banks[bankat];bankat+=1;stopped=False
            for kind in ['plant','null']:
                for i in range(2 if stage=='pilot' else 4):
                    ent=next(e for e in seal['entries'] if e['host']==d['id'] and e['bank_rung']==rung and e['kind']==kind and e['case']==i);row=dict(host=d['id'],bank_rung=rung,ladder=ladder,kind=kind,case=i)
                    remain=deadline-time.time()
                    if stopped:row['call']=dict(status='UNRUN_FIRST_PLANT_WALL')
                    elif remain<12:row['call']=dict(status='UNRUN_STAGE_TIME_LIMIT',external_blocker='7500/8700secondstage deadline')
                    else:
                        aux=read(ROOT/ent['aux']['path']);ct=read(ROOT/ent['input']['path'])['ciphertext'];seconds=min(900 if stage=='pilot' and rung=='R2' and ladder=='CO' and kind=='plant' and i==0 else 600,remain-3);tag=f'{stage}_{d["id"]}_{rung}_{ladder}_{kind}{i}';c=call(d,rung,ct,tag,seconds,crib=aux.get(ladder) if ladder.startswith('C') and ladder!='CO' else None,dials=aux['D'] if ladder=='D' else None,support=ladder=='CO');row['call']=c
                        print(stage,d['id'],rung,ladder,kind,i,c['status'],round(c['seconds'],3),flush=True)
                        if c['status']=='CAPPED':
                            stopped=True
                            if stage=='pilot' and rung=='R2' and kind=='plant' and i==0:routes.append(dict(host=d['id'],ladder=ladder,bank_rung='R1'))
                    rows.append(row);write(R/f'{stage.upper()}_PROGRESS1160.json',dict(rows=rows))
    write(R/f'{stage.upper()}_OUTPUT_SEAL1160.json',dict(rows=rows,all_outputs_before_grading=True));checkpoint(stage+' solver outputs sealed before answers revealed')

def grade(stage):
    from pb1160_readability import features,independent_features
    frozen(R/f'{stage.upper()}_OUTPUT_SEAL1160.json');seal=read(R/f'{stage.upper()}_INPUT_SEAL1160.json')['entries'];outputs=read(R/f'{stage.upper()}_OUTPUT_SEAL1160.json')['rows'];routes=sorted({(r['host'],r['bank_rung'],r['ladder']) for r in outputs});rows=[]
    for host,rung,ladder in routes:
        d=next(d for d in DESIGNS if d['id']==host);ps=[];ns=[]
        for row in [r for r in outputs if (r['host'],r['bank_rung'],r['ladder'])==(host,rung,ladder)]:
            ent=next(e for e in seal if all(e[k]==row[k] for k in ['host','bank_rung','kind','case']));c=row['call'];o=read(ROOT/c['output']['path']) if 'output' in c else dict(status=c['status']);ct=read(ROOT/ent['input']['path'])['ciphertext'];r=dict(case=row['case'],seed=ent['seed'],status=o['status'],seconds=c.get('seconds'),output=c.get('output'))
            if o['status']=='SAT':verify(d,rung,ct,o)
            if row['kind']=='plant':
                a=read(ROOT/ent['answer']['path']);assert literal(d,a['key'],a['plaintext'])==ct;correct=sum(x==y for v,w in zip(a['plaintext'],o.get('plaintext',[])) for x,y in zip(v,w)) if o['status']=='SAT' else None;r.update(correct=correct,total=1027,success=correct is not None and correct>=1007,equivalence_certified=o['status']=='SAT',residual_count=1027-correct if correct is not None else None,planted_key_commitment=ent['answer'],exact=correct==1027);ps.append(r)
            else:
                score=None;readable=None
                if o['status']=='UNSAT':readable=False
                if o['status']=='SAT':
                    score=features(o['plaintext']);ind=independent_features(o['plaintext']);assert all(abs(score[k]-ind[k])<1e-7 for k in score);readable=score['accepted_v3']
                r.update(readable=readable,A27_v3=score,changed_cells=read(ROOT/ent['certificate']['path'])['changes']);ns.append(r)
        quiet=len(ns)==(2 if stage=='pilot' else 4) and all(n['readable'] is False for n in ns);successes=sum(p['success'] for p in ps)
        powered=len(ps)==2 and successes==2 and quiet
        verdict=('FULL_POWERED' if powered else 'WALL' if any(p['status'] in ['CAPPED','UNRUN_FIRST_PLANT_WALL','UNRUN_STAGE_TIME_LIMIT'] for p in ps+ns) else 'NOT_POWERED') if stage=='pilot' else ('GATE_PASS' if len(ps)==4 and successes>=3 and quiet else 'GATE_FAIL')
        rows.append(dict(host=host,bank_rung=rung,ladder=ladder,plants=ps,nulls=ns,verdict=verdict,successes=successes))
    write(R/('LADDER1160.json' if stage=='pilot' else 'GATE1160.json'),dict(rows=rows,outputs_sealed_before_grading=True));clock('stage2_complete' if stage=='pilot' else 'stage3_complete',verdicts=dict(collections.Counter(r['verdict'] for r in rows)));checkpoint(stage+' named plaintext accuracy and exact equivalent-key certificates')

def gate_protocol():
    rows=read(R/'LADDER1160.json')['rows'];routes=[]
    for d in DESIGNS:
        for l in ['CO','C12','C24','C49']:
            candidates=[r for r in rows if r['host']==d['id'] and r['ladder']==l and r['verdict']=='FULL_POWERED']
            if candidates:
                r=sorted(candidates,key=lambda r:r['bank_rung']!='R2')[0];routes.append(dict(host=d['id'],bank_rung=r['bank_rung'],ladder=l,gate_kind='CIPHERTEXT_ONLY' if l=='CO' else 'WEAKER_OPENING_CRIB'));break
    write(R/'GATE_PROTOCOL1160.json',dict(Lstar_by_host={r['host']:r['ladder'] for r in routes},status='FROZEN_BEFORE_GATE_CASE_GENERATION',routes=routes,success_rule=read(R/'PROTOCOL1160.json')['gate'],solver_pins=read(R/'PROTOCOL1160.json')['files'],pilot=pin(R/'LADDER1160.json'),budget_seconds=600,R2_CO_plant0_seconds=900));checkpoint('stage3 freeze most ciphertext-only powered rung before gate generation')
    if not routes:
        # A draft is local and unsubmitted. Only an R2 wall measured within10x
        # its cap qualifies; no extra solver study is started.
        walls=[r for r in read(R/'PILOT_OUTPUT_SEAL1160.json')['rows'] if r['bank_rung']=='R2' and r['call']['status']=='CAPPED' and r['call'].get('seconds',1e9)<=9000]
        if walls:write(R/'REQUEST_DRAFT_1160_READY.json',dict(status='READY_NOT_SUBMITTED',submitted=False,reason='No opening/ciphertext FULL_POWERED rung; R2 reached wall within10xcap.',wall_calls=walls,proposed_next='Develop stronger exact phase/naming propagation on fresh supplied-dial synthetic cases.'))
if __name__=='__main__':
    if sys.argv[1] in ['protocol','gate_protocol']:globals()[sys.argv[1]]()
    else:globals()[sys.argv[1]](sys.argv[2])
