"""Exact reduced survivor oracles and fresh full-size puzzle controls."""
import sys
sys.dont_write_bytecode = True
from dr1128_solver import *
def loadcores():
    rows=[]
    for directory,step in [('m91whole_1117_20261106',1117),('marathon92_1120_20261106',1120),('widen_1121_20261106',1121)]:
        # Only names in these three explicitly authorized certificate namespaces.
        ps=subprocess.check_output(['git','ls-files',f'results/{directory}/CORE_*_{step}.json'],cwd=ROOT,text=True).splitlines()
        for p in ps:
            assert re.fullmatch(r'results/'+directory+r'/CORE_[A-Z_]+_'+str(step)+r'\.json',p)
            c=read(ROOT/p)
            proof=c.get('independent_literal',{})
            certified=(isinstance(proof,dict) and proof.get('status')=='UNSAT') or (isinstance(proof,list) and bool(proof) and all(v.get('status')=='UNSAT' for v in proof))
            if not c.get('facts') or not certified:continue
            rows.append(dict(step=step,receipt=pin(p),facts=c['facts'],status=c['status']))
    union={}
    for r in rows:
        for f in r['facts']:
            e=tuple(f['edge']);entry=union.setdefault(e,dict(edge=list(e),sources=[]))
            entry['sources'].append(dict(path=r['receipt']['path'],id=f['id']))
    fs=[dict(id=i,**f) for i,f in enumerate(sorted(union.values(),key=lambda f:f['edge']))]
    write(R/'CORE_INPUTS1128.json',dict(receipts=[{k:v for k,v in r.items() if k!='facts'} for r in rows],certificate_count=len(rows),union_facts=fs,union_size=len(fs),scope='Only literal physical edge facts are transferred. Their old fixed chart/step axioms and their UNSAT verdicts are not transferred to the unknown class. No packet reconstruction or import.'))
    return rows,fs
def soundness():
    (R/'SOUNDNESS1128.md').write_text('''# SOUNDNESS1128

For a ring of prime size n, a puzzle letter advances by one of A distinct nonzero steps D, and a shared glyph bijection names the emitted chart site. P is a permutation fixing zero with P[1:A+1]=D. Before clock 49 use the identity chart; thereafter body b uses P^b. G1 adds the increasing-tail constraint P[A+1]<...<P[n-1], exactly the ascending complement construction. G2 frees that tail. Consequently G1 is contained in G2.

The CP master gives each observed glyph one distinct coordinate x[g] and gives reset a separate q, which may equal a glyph coordinate. Inverse chart channels satisfy P[z[b,g]]=z[b-1,g], with z[0,g]=x[g]. A physical fact (u,v,p,c) says (z[c,v]-z[p,u]) mod n belongs to D; the reset sentinel uses q in place of z[p,u]. Every unused glyph naming extends to a permutation. These constraints are necessary and sufficient for the selected fact conjunction, without source-language or assumed-copy equations. Every SAT witness is checked by forward card movements. Z3 independently uses bounded integers, array selections and modular disjunctions. Reduced controls compare complete projected P,q,full-naming survivor sets against literal exhaustive enumeration.

The fixed-P census receives explicit step tables and forward body charts through the unchanged1120 native engine, copied into owned source files. It enumerates every naming completion and reset, and ranks only a COMPLETE set by SELECTOR1076. Capped calls have no SAT/UNSAT or language-selection credit. Every solver/build child has a parent hard watchdog at cap+10 seconds. Build and setup are charged to the outer budget, and the child exit, status and returned result are persisted before any caller assertion.

A failed complete census permits a refutation only when the pinned-P CP master proves a physical fact subset UNSAT and a separately written forward-step literal enumerator confirms that subset UNSAT. CP assumptions supply a sufficient core, then quick greedy deletion may reduce it; no minimality claim is needed. Learning these physical facts in one shared master cannot remove any codebook compatible with the whole packet, since each learned fact is observed in that packet and independently rechecked. It may remove the tested codebook and others. A master UNSAT excludes the entire named rung only with independent confirmation; UNKNOWN never excludes it. Blocking a codebook alone is not substituted for a fact certificate.

Prior certified cores refer to old fixed charts. Their factual observations transfer, but their old impossibility verdicts do not. In particular, the final1120 census includes GRAY_JUMP, whose source uses inherited charts rather than P_D powers; a replay under changed charts is a separate query and is never described as the same certificate. Stage1 explicitly audits this premise. Strict-null infeasibility is a failure and is never redrawn. Pilot inputs precede calls and all outputs precede grading in pushed checkpoints; separation is procedural within one executor, not independent-human or OS isolation. POWERED or Stage2 SAT witnesses permit report-only frozen Eye exclusion loops; only POWERED permits recovery qualification, and only a subsequent fresh owner gate permits Eye language selection.
''')
def reduced():
    rows=[]
    for case in range(12):
        n=3 if case<4 else 5;A=1 if n==3 else 2;B=2;switch=2;rng=random.Random(1128001000+case)
        D=rng.sample(range(1,n),A);P=permutation(D,n);sigma=rng.sample(range(n),n);q=rng.randrange(n)
        ct=encode(D,P,q,[[rng.randrange(A) for _ in range(5)] for _ in range(B)],sigma,switch)
        if case%3==1:ct[0][1]=ct[0][0]
        fs=physical_facts(ct,n,switch)
        if case%3==2:fs=fs[::3]
        for rung in ['G1','G2']:
            spec=dict(n=n,A=A,B=B,rung=rung,facts=fs,labels=list(range(n)),enumerate=True)
            ex,er=master(spec,f'reduced{case}_{rung}_exhaustive',30,'exhaustive')
            co,cr=master(spec,f'reduced{case}_{rung}_cp',30)
            zo,zr=master(dict(spec,enumerate=False),f'reduced{case}_{rung}_z3',10,'z3')
            expected={canonical(w) for w in ex['witnesses']};actual={canonical(w) for w in co.get('witnesses',[])}
            ok=co['status'] in ['SAT','UNSAT'] and bool(expected)==(co['status']=='SAT') and actual==expected and (co.get('enumeration_complete',True)) and zo['status']==('SAT' if expected else 'UNSAT')
            row=dict(case=case,n=n,A=A,rung=rung,exhaustive_survivors=len(expected),cp_survivors=len(actual),cp_status=co['status'],z3_status=zo['status'],pass_=ok,seconds=er['seconds']+cr['seconds']+zr['seconds']);rows.append(row)
            write(R/'REDUCED_CONTROLS1128.json',dict(status='RUNNING' if ok else 'FAILED_CONTROL',rows=rows))
            assert ok,('FAILED_CONTROL_REDUCED',row)
    write(R/'REDUCED_CONTROLS1128.json',dict(status='PASS',instances=12,rung_comparisons=len(rows),rows=rows))
    return rows
def full_controls():
    rows=[]
    for case,seed in enumerate(range(1128100000,1128100004)):
        rng=random.Random(seed);D=rng.sample(range(1,83),27);P=permutation(D);q=rng.randrange(83);sigma=rng.sample(range(83),83)
        pt=[[rng.randrange(27) for _ in range(length)] for length in L];ct=encode(D,P,q,pt,sigma)
        answer=dict(seed=seed,D=D,P=P,q=q,naming=sigma,plaintext=pt,ciphertext=ct);write(G/f'answers/control{case}.json',answer)
        spec=dict(n=83,A=27,B=9,rung='G1',pin_D=D,facts=physical_facts(ct),hint=dict(P=P,q=q,assignment=[[g,sigma.index(g)] for g in range(83)]))
        o,r=master(spec,f'full_control{case}_cp',20);c,cr=census(P,D,ct,f'full_control{case}_census',20)
        true=False;keys=0;reencrypt=True
        if (ROOT/c['key_file']).exists():
            for line in (ROOT/c['key_file']).read_text().splitlines():
                w=json.loads(line);keys+=1;reencrypt &= literal_reencrypt(P,D,ct,w);true |= w['key']==q and w['naming']==sigma and w['text']==pt
        good=o['status']=='SAT' and c['status']=='COMPLETE' and true and reencrypt
        rows.append(dict(seed=seed,status=o['status'],census_status=c['status'],keys=keys,true_key_kept=true,all_keys_reencrypt=reencrypt,pass_=good,artifact=pin(G/f'answers/control{case}.json')))
        write(R/'FULL_CONTROLS1128.json',dict(status='RUNNING' if good else 'FAILED_CONTROL',rows=rows));assert good,('FAILED_CONTROL_FULL',rows[-1])
    write(R/'FULL_CONTROLS1128.json',dict(status='PASS',rows=rows))
    return rows
def faults():
    rows=[]
    for case in range(4):
        rung='G1' if case<2 else 'G2';g=case;context=0 if case%2==0 else 3
        spec=dict(n=83,A=27,B=9,rung=rung,facts=[dict(id=0,edge=[g,g,context,context])])
        co,cr=master(spec,f'fault{case}_cp',10);zo,zr=master(spec,f'fault{case}_z3',10,'z3')
        good=co['status']==zo['status']=='UNSAT';rows.append(dict(case=case,rung=rung,context=context,cp=co['status'],z3=zo['status'],pass_=good))
        write(R/'FAULT_CONTROLS1128.json',dict(status='RUNNING' if good else 'FAILED_CONTROL',rows=rows));assert good,('FAILED_CONTROL_FAULT',rows[-1])
    write(R/'FAULT_CONTROLS1128.json',dict(status='PASS',rows=rows));return rows
def model_namespace():
    ns=dict(globals());ns['lru_cache']=__import__('functools').lru_cache
    ns['NEW_MODELS']=['ODD_RANK','SQUARE_RANK','TRIANGLE_RANK','GOLDEN_RANK','BITRANK_H0','BITRANK_H1','SYMMETRIC_RANK','RECIPROCAL_RANK','FIBONACCI_RANK']
    defs(ROOT/'scripts/m92_1120_models.py',{'steps','inherited_steps','inherited_chart','walkperm','chart'},ns)
    return ns

def premise_match():
    """No solving: compare all forward chart points with committed1120 law."""
    ns=model_namespace();oldpins=read(ROOT/'results/marathon92_1120_20261106/FREEZE1120.json')
    source=next(p for p in oldpins['pins'] if p['path']=='scripts/m92_1120_models.py')
    assert sha(ROOT/source['path'])==source['sha256'],'1120_MODEL_PIN_MISMATCH'
    index=read(ROOT/'results/marathon92_1120_20261106/EYE_CENSUS1120.json');rows=[]
    for row in index['rows']:
        name=row['model'];path=row['core']['receipt']['path']
        assert re.fullmatch(r'results/marathon92_1120_20261106/CORE_[A-Z_]+_1120.json',path)
        assert sha(ROOT/path)==row['core']['receipt']['sha256']
        core=read(ROOT/path);D=list(ns['steps'](name));P=permutation(D)
        match=all(list(ns['chart'](name,b))==charts(P,9)[b] for b in range(9))
        rows.append(dict(model=name,receipt=pin(path),D=D,P=P,charts_match_old_certificate=match,chart_points_checked=747,facts=len(core['facts']),replay_role='UNSAT_REPLAY' if match else 'POSITIVE_TRANSFER'))
    expected={'TRIANGLE_RANK','SYMMETRIC_RANK','RECIPROCAL_RANK','FIBONACCI_RANK'}
    assert {r['model'] for r in rows if r['charts_match_old_certificate']}==expected
    assert {r['model'] for r in rows if not r['charts_match_old_certificate']}=={'GRAY_JUMP'}
    obj=dict(status='PASS',before_any_solver=True,source_pin=source,rows=rows,UNSAT_replays=sorted(expected),removed=['GRAY_JUMP'],not_a_replay=dict(SQUARE_RANK='Unpowered in1120; no Eye exclusion certificate'),rule='P_D exactly as1120; old physical facts transfer, old chart axioms and UNSAT verdicts transfer only when the full forward charts match.',Eye_packet_imports=0)
    write(R/'PREMISE_MATCH1128.json',obj);return obj

def pinned_cores(premise,lever=False):
    rows=[]
    for row in premise['rows']:
        if not row['charts_match_old_certificate']:continue
        name=row['model'];core=read(ROOT/row['receipt']['path']);D=row['D'];P=row['P']
        label=f'pinned_{name}'+('_lever' if lever else '')
        spec=dict(n=83,A=27,B=9,rung='G1',pin_D=D,facts=core['facts'],core=True)
        if lever:spec['speed_lever']='per_core_pair_intersection'
        clock('stage1_replay_before',model=name,lever=lever,cap=300)
        co,cr=master(spec,label+'_cp',300)
        li,lr=literal_core(P,D,core['facts'],label+'_literal',300)
        good=co['status']==li['status']=='UNSAT'
        rows.append(dict(model=name,receipt=row['receipt'],D=D,charts_match_old_certificate=True,master=co,literal=li,cp_status=co['status'],literal_status=li['status'],master_seconds=cr['seconds'],literal_seconds=lr['seconds'],pass_=good,lever=lever))
        write(R/('PINNED_CORE_LEVER1128.json' if lever else 'PINNED_CORE_CONTROLS1128.json'),dict(status='RUNNING',rows=rows))
        clock('stage1_replay_complete',model=name,cp=co['status'],literal=li['status'],seconds=cr['seconds'])
        if co['status']=='SAT' or li['status']!='UNSAT':raise RuntimeError('FAILED_CONTROL_REPLAY_VALUE')
    write(R/('PINNED_CORE_LEVER1128.json' if lever else 'PINNED_CORE_CONTROLS1128.json'),dict(status='PASS' if all(r['pass_'] for r in rows) else 'CAPPED',rows=rows))
    return rows

def positive_transfer(premise):
    row=next(r for r in premise['rows'] if r['model']=='GRAY_JUMP');facts=read(ROOT/row['receipt']['path'])['facts'];assert len(facts)==105
    spec=dict(n=83,A=27,B=9,rung='G1',pin_D=row['D'],facts=facts)
    co,cr=master(spec,'positive_GRAY_JUMP_cp',300);li,lr=literal_core(row['P'],row['D'],facts,'positive_GRAY_JUMP_literal',300)
    checked=0
    if co['status']=='SAT':
        for w in co['witnesses']:assert literal_check(spec,w);checked+=1
    if li['status']=='SAT':
        w=dict(P=row['P'],q=0,assignment=li['assignment'])
        if 83 in dict(w['assignment']):w['q']=dict(w['assignment'])[83];w['assignment']=[x for x in w['assignment'] if x[0]!=83]
        assert literal_check(spec,w);checked+=1
    good=co['status']==li['status']=='SAT' and checked>=2
    write(R/'POSITIVE_TRANSFER1128.json',dict(status='PASS' if good else 'FAILED_CONTROL',master=co,literal=li,checked_witnesses=checked,facts=105,master_seconds=cr['seconds'],literal_seconds=lr['seconds'],scope='Core-only witnesses under P_D; no full Eye packet compatibility claim.'))
    assert good,'FAILED_CONTROL_POSITIVE_TRANSFER'
    return good

def main():
    clock('stage1_before');premise=premise_match();soundness()
    # Each same-chart equal-glyph fact forces inverse-coordinate delta zero;
    # every legal D excludes zero. This proof does not depend on a solver.
    proof=dict(status='PROVEN_BEFORE_SOLVING',faults=[dict(case=i,rung='G1' if i<2 else 'G2',glyph=i,context=0 if i%2==0 else 3,delta=0,allowed_nonzero_steps=list(range(1,83)),contradiction='P^context is bijective, so equal glyphs give equal inverse coordinates; zero is excluded from D.') for i in range(4)])
    assert all(0 not in f['allowed_nonzero_steps'] for f in proof['faults']);write(R/'FAULT_PREMISES1128.json',proof)
    # Verify the hard kill on an owned deliberately overdue child.
    dog=child('watchdog_control',[sys.executable,'-c','import time; time.sleep(20)'],.1,result_json=False)
    assert dog['hard_killed'] and dog['status']=='WATCHDOG_CAP'
    write(R/'WATCHDOG_CONTROL1128.json',dog)
    build_rows=build();cores,fs=loadcores();assert len(cores)==26 and len(fs)==241
    reduced_rows=reduced();full_rows=full_controls();fault_rows=faults();pin_rows=pinned_cores(premise)
    positive_transfer(premise)
    capped=any(r['cp_status'] in ['CAPPED','WATCHDOG_CAP'] for r in pin_rows)
    lever_rows=[]
    if capped:
        write(R/'SPEED_LEVER1128.json',dict(status='DISCLOSED_BEFORE_RETRY',lever='per_core_pair_intersection',meaning='For pinned P only, intersect all forward fact relations for each glyph pair before table encoding. These are conjunctions of existing facts, with exact same-glyph and injectivity filtering; no new physical premise or guessed key.',retry_count=1,cap=300))
        checkpoint('stage1 persist capped replays and disclose one per-core speed lever')
        lever_rows=pinned_cores(premise,True)
    active=lever_rows or pin_rows
    status='PASS' if all(r['pass_'] for r in active) else 'DERIVE2_MASTER_WALL'
    write(R/'CONTROLS1128.json',dict(status=status,reduced_instances=12,reduced_rung_comparisons=len(reduced_rows),full_supplied_key_cases=len(full_rows),proven_premise_faults=len(fault_rows),matching_replays=active,initial_replays=pin_rows,positive_transfer='PASS',builds=build_rows,no_Eye_packet_import=True))
    clock('stage1_complete',status=status);checkpoint('stage1 corrected replay qualification '+status)
if __name__=='__main__':main()
