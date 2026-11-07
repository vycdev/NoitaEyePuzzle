"""Prospective synthetic pilot/gate; consumer receives permitted puzzle inputs."""
from pc1166_solver import *
from pc1166_source import source
from pc1166_nulls import strict_null
LADDERS=['D','C24','C12','M24','M12','CO']

def protocol():
    assert read(R/'CONTROLS1166.json')['status']=='PASS'
    files=[pin(p) for p in sorted((ROOT/'scripts').glob('pc1166_*')) if p.suffix in ['.py','.cpp']]
    write(R/'PROTOCOL1166.json',dict(status='FROZEN_BEFORE_FRESH_PILOT_GENERATION',hosts=DESIGNS,bank='R2',rungs=LADDERS,nominal_cap_seconds=600,CO_plant0_cap=900,stage2_deadline_seconds=7200,wall_fallback_at_seconds=6300,stage3_deadline_seconds=9000,hard_cap_seconds=12600,scheduler='Rungs in declared order; both host plant0 calls first, then plant1/nulls if nominal cap fits after reserving all later plant0 nominal caps; primary calls reserve60seconds for each later host/rung plant0. All unspent time passes to later calls. No first-WALL stop. Calls get nominal cap or explicit stage-deadline truncation preserving60seconds per remaining primary; no truncated call is described as a full-budget benchmark. At6300 assess wall fallback only if every new rung has been called; otherwise continue the required ladder to7200, then record unresolved horizons and use authorized C49/ungated legality fallback if no power. Unrun calls stay UNRUN_TIME_LIMIT.',mask_rule='M24: 49bit mask true iff all9ciphertexts agree at that opening position; supply parent true named ranks at true bits, -1 at blanks. M12: keep zero-based even indexed members of M24 named-position list (first,third,...). Same parent mask/crib supplied to matched null.',source_rule='Unchanged1147verbatimbookwindow/source forks/copies/no adjacent emitted equality; no solver-conditioned redraw. Pilot uses next2books; gate uses last4; one key/book draw. Canonical R2B0=0 before generation. Same seeds across hosts, related rather than independent cohorts.',pilot_success='Both plants>=1007/1027; each residual certified by two legal full keys yielding identical ciphertext; exact re-encryption; both matched nulls UNSAT. No gate credit for D alone.',Lstar_rule='Least informative powered opening rung by supplied named cell count, then CO,M12,M24,C12,C24. C49 remains historical powered fallback, not regraded or a new1166gate.',gate_rule='Freeze selected rung/settings before4freshplant/nullgeneration.>=3/4owner-rule successes and all4nulls UNSATorcompleteA27v3unreadable, exactphysicalreencryption. Unique plaintext still requires exact; ambiguity credit is actual same-ciphertext legal pair.',solver='PCHRON body-first chronological frontiers across all9messages; global modular graph, rank/phase propagation, Hall matching after every assignment, sound observed-site/rank count bounds. Calibration unigram order only; native90%of(seconds-10),CP-SATcompletion remaining(seconds-10),2legal pair-swap naming passes<=8seconds. One numerical worker/thread;6GiB child guards/watchdogs. Timeout CAPPED never rejection.',null_rule='Unchanged strict1084copy-preservingblocknull>=30changes;truth supplied only to generation for parent-source modular contradiction, not solver.',seal='Inputs and outputs committed/pushed before solve and before grading. Procedural one-executor separation, no OS secrecy claim.',seeds=read(R/'RESERVATIONS1166.json'),sources=pin(R/'SOURCES1166.json'),language=pin(R/'LANGUAGE1166.json'),readability=pin(R/'READABILITY1166.json'),files=files,Eye_imports=0))
    clock('stage1_complete');checkpoint('stage1 exhaustive controls and frozen chronological pilot')

def generate(stage):
    frozen(R/'PROTOCOL1166.json');books=read(R/'SOURCES1166.json')['books'];entries=[];count=2 if stage=='pilot' else 4
    hosts=DESIGNS if stage=='pilot' else [d for d in DESIGNS if d['id'] in read(R/'GATE_PROTOCOL1166.json')['Lstar_by_host']]
    for d in hosts:
        for i in range(count):
            seed=(1166100000 if stage=='pilot' else 1166400000)+i;ns=(1166150000 if stage=='pilot' else 1166450000)+i;book=books[i+(2 if stage=='pilot' else 4)];key=draw(d,'R2',seed);c=key['bank'][0];key=dict(bank=[(x-c)%83 for x in key['bank']],dials=[(x+c)%83 for x in key['dials']]);pt,prov=source(d,key,(ROOT/book['normalized']['path']).read_text(),seed);assert pt is not None,prov;ct=encode(d,key,pt);assert literal(d,key,pt)==ct
            mask=[len({r[t] for r in ct})==1 for t in range(49)];pos=[t for t,v in enumerate(mask) if v];half=set(pos[::2]);m12=[t in half for t in range(49)]
            aux=dict(D=key['dials'],C49=[r[:49] for r in pt],C24=[r[:24] for r in pt],C12=[r[:12] for r in pt],M24=[[a if mask[t] else -1 for t,a in enumerate(r[:49])] for r in pt],M12=[[a if m12[t] else -1 for t,a in enumerate(r[:49])] for r in pt],masks=dict(M24=mask,M12=m12))
            base=f'{stage}_{d["id"]}_{i}';ap=G/f'answers/{base}.json';ip=G/f'inputs/{base}_plant.json';up=G/f'inputs/{base}_aux.json';write(ap,dict(key=key,plaintext=pt,provenance=prov,seed=seed,book=book['book']));write(ip,dict(ciphertext=ct));write(up,aux)
            entries.append(dict(host=d['id'],kind='plant',case=i,seed=seed,book=book['book'],input=pin(ip),aux=pin(up),answer=pin(ap),mask_named_positions=dict(M24=pos,M12=pos[::2])))
            childct,cert=strict_null(d,ct,ns,truth=pt);assert cert['parent_plaintext_exclusion']['all_banks_and_dials_excluded'];np=G/f'inputs/{base}_null.json';cp=G/f'outputs/{base}_nullcert.json';write(np,dict(ciphertext=childct));write(cp,cert);entries.append(dict(host=d['id'],kind='null',case=i,seed=ns,input=pin(np),aux=pin(up),certificate=pin(cp)))
    write(R/f'{stage.upper()}_INPUT_SEAL1166.json',dict(entries=entries,before_solving=True));checkpoint(stage+' input and permitted auxiliary commitments')

def call(d,ct,tag,seconds,crib=None,dials=None,support=False):
    ip=G/f'inputs/{tag}_call.json';op=G/f'outputs/{tag}.json';write(ip,dict(design=d,ciphertext=ct,tag=tag,seconds=seconds,crib=crib,dials=dials,support=support))
    c=child([sys.executable,'-B','scripts/pc1166_solver.py',str(ip),str(op)],seconds,G/f'outputs/{tag}_controller.log')
    if c['returncode']==0 and op.exists():o=read(op)
    else:o=dict(status='CAPPED' if c['outer_capped'] or c['returncode']==71 else 'ERROR',call=c);write(op,o)
    return dict(status=o['status'],seconds=c['seconds'],input=pin(ip),output=pin(op),call=c)

def run(stage):
    clock('stage2_before' if stage=='pilot' else 'stage3_before');seal=read(R/f'{stage.upper()}_INPUT_SEAL1166.json')['entries'];frozen(R/f'{stage.upper()}_INPUT_SEAL1166.json');rows=[];deadline=7200 if stage=='pilot' else 9000
    if stage=='pilot':
        tasks=[(l,d,kind,i) for l in LADDERS for kind,i in [('plant',0),('plant',1),('null',0),('null',1)] for d in DESIGNS]
    else:
        tasks=[(l,next(d for d in DESIGNS if d['id']==h),kind,i) for h,l in read(R/'GATE_PROTOCOL1166.json')['Lstar_by_host'].items() for kind in ['plant','null'] for i in range(4)]
    for ti,(l,d,kind,i) in enumerate(tasks):
        ent=next(e for e in seal if e['host']==d['id'] and e['kind']==kind and e['case']==i);row=dict(host=d['id'],rung=l,kind=kind,case=i)
        nominal=900 if stage=='pilot' and l=='CO' and kind=='plant' and i==0 else 600;remain=deadline-elapsed()-15
        future=[t for t in tasks[ti+1:] if t[2]=='plant' and t[3]==0] if stage=='pilot' else []
        reserve_full=sum(900 if t[0]=='CO' else 600 for t in future);reserve_min=60*len(future)
        optional=stage=='pilot' and (kind=='null' or i==1)
        if remain<12 or (optional and remain-reserve_full<nominal):c=dict(status='UNRUN_TIME_LIMIT',blocker='Frozen7200secondstage deadline and reserved later-rung plant0 coverage',nominal_cap_seconds=nominal)
        else:
            aux=read(ROOT/ent['aux']['path']);ct=read(ROOT/ent['input']['path'])['ciphertext'];seconds=min(nominal,max(.1,remain-reserve_min));c=call(d,ct,f'{stage}_{d["id"]}_{l}_{kind}{i}',seconds,crib=aux.get(l) if l.startswith(('C','M')) and l!='CO' else None,dials=aux['D'] if l=='D' else None,support=l=='CO');c.update(nominal_cap_seconds=nominal,requested_cap_seconds=seconds,stage_truncated=seconds<nominal-.01)
        row['call']=c;rows.append(row);write(R/f'{stage.upper()}_PROGRESS1166.json',dict(rows=rows));print(stage,d['id'],l,kind,i,c['status'],round(c.get('seconds',0),3),flush=True)
    write(R/f'{stage.upper()}_OUTPUT_SEAL1166.json',dict(rows=rows,before_answer_grading=True));checkpoint(stage+' solver outputs sealed before grading')

def grade(stage):
    from pc1166_readability import features,independent_features
    frozen(R/f'{stage.upper()}_OUTPUT_SEAL1166.json');entries=read(R/f'{stage.upper()}_INPUT_SEAL1166.json')['entries'];raw=read(R/f'{stage.upper()}_OUTPUT_SEAL1166.json')['rows'];graded=[]
    for h,l in dict.fromkeys((r['host'],r['rung']) for r in raw):
        d=next(d for d in DESIGNS if d['id']==h);ps=[];ns=[]
        for row in [r for r in raw if r['host']==h and r['rung']==l]:
            ent=next(e for e in entries if e['host']==h and e['kind']==row['kind'] and e['case']==row['case']);c=row['call'];o=read(ROOT/c['output']['path']) if 'output' in c else dict(status=c['status']);v=dict(case=row['case'],status=o['status'],seconds=c.get('seconds',0),nominal_cap_seconds=c.get('nominal_cap_seconds'),requested_cap_seconds=c.get('requested_cap_seconds'),stage_truncated=c.get('stage_truncated',False),output=c.get('output'))
            if row['kind']=='plant':
                ans=read(ROOT/ent['answer']['path']);ct=read(ROOT/ent['input']['path'])['ciphertext'];assert encode(d,ans['key'],ans['plaintext'])==ct;correct=None;cert=False
                if o['status']=='SAT':
                    verify(d,'R2',ct,o);correct=sum(a==b for x,y in zip(ans['plaintext'],o['plaintext']) for a,b in zip(x,y));cert=literal(d,ans['key'],ans['plaintext'])==literal(d,o['key'],o['plaintext'])==ct
                v.update(correct=correct,total=1027,equivalence_certified=cert,success=correct is not None and correct>=1007 and cert,named_cells=(0 if l in ['D','CO'] else sum(a>=0 for cr in read(ROOT/ent['aux']['path'])[l] for a in cr)));ps.append(v)
            else:
                readable=False if o['status']=='UNSAT' else None
                if o['status']=='SAT':
                    ct=read(ROOT/ent['input']['path'])['ciphertext'];verify(d,'R2',ct,o);f=features(o['plaintext']);ind=independent_features(o['plaintext']);assert all(abs(f[k]-ind[k])<1e-7 for k in f);readable=f['accepted_v3'];v['A27v3']=f
                v['readable']=readable;ns.append(v)
        successes=sum(v['success'] for v in ps);quiet=all(n['status']=='UNSAT' for n in ns) if stage=='pilot' else all(n['readable'] is False for n in ns);ncase=2 if stage=='pilot' else 4
        powered=len(ps)==ncase and len(ns)==ncase and successes>=(2 if stage=='pilot' else 3) and quiet
        graded.append(dict(host=h,rung=l,plants=ps,nulls=ns,successes=successes,verdict=('FULL_POWERED' if stage=='pilot' else 'GATE_PASS') if powered else 'WALL' if any(v['status'] in ['CAPPED','UNRUN_TIME_LIMIT'] for v in ps+ns) else 'NOT_POWERED'))
    write(R/('LADDER1166.json' if stage=='pilot' else 'GATE1166.json'),dict(rows=graded,outputs_sealed_before_answers=True));clock('stage2_complete' if stage=='pilot' else 'stage3_complete');checkpoint(stage+' owner-rule grading and physical equivalence certificates')

def gate_protocol():
    rows=read(R/'LADDER1166.json')['rows'];routes={}
    for d in DESIGNS:
        candidates=[r for r in rows if r['host']==d['id'] and r['rung']!='D' and r['verdict']=='FULL_POWERED']
        if candidates:
            best=min(candidates,key=lambda r:(r['plants'][0]['named_cells'],['CO','M12','M24','C12','C24'].index(r['rung'])));routes[d['id']]=best['rung']
    write(R/'GATE_PROTOCOL1166.json',dict(status='FROZEN_BEFORE_GATE_GENERATION',Lstar_by_host=routes,fallback='C49 historical1160gate;UNGATEDlegality if no new gate',cap_seconds=600,success_rule=read(R/'PROTOCOL1166.json')['gate_rule'],solver_pins=[pin(ROOT/'scripts'/p) for p in ['pc1166_solver.cpp','pc1166_solver.py','pc1166_cp.py','pc1166_native.py','pc1166_campaign.py']]))
    if not routes:
        write(R/'WALL_HORIZONS1166.json',dict(rows=[dict(host=r['host'],rung=r['rung'],supplied_named_cells=r['plants'][0]['named_cells'],plant_calls=[dict(case=p['case'],status=p['status'],seconds=p['seconds']) for p in r['plants']],first_death=None,reason='Capped calls supply no SAT/UNSAT death endpoint') for r in rows],wall_time=elapsed()))
        write(R/'REQUEST_DRAFT_1166_READY.json',dict(status='READY_NOT_SUBMITTED',submitted=False,proposed_awake_seconds=120000,within_10x_step_budget=True,proposal='Run complete two-plant/two-null R2chronological ladder with6000seconds/call at all6rungs, prioritized DthenC24, one numerical worker;noEyeuntilrecoverygate.',wall_receipt=pin(R/'WALL_HORIZONS1166.json')))
    checkpoint('stage3 selected rung freeze or wall-horizon long-job draft')
if __name__=='__main__':
    if sys.argv[1] in ['protocol','gate_protocol']:globals()[sys.argv[1]]()
    else:globals()[sys.argv[1]](sys.argv[2])
