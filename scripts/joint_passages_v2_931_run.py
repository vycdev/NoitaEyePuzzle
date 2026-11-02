"""Step931: frozen synthetic supplied-information ladder, no Eye inputs."""
from joint_passages_v2_931_common import *
import argparse, subprocess, random, copy, itertools, collections, urllib.request, re, types
from functools import lru_cache
from joint_passages_v2_931_check import check,validate_input,input_plan
from joint_passages_v2_931_engine import encrypt,verify

PY=sys.executable
BINARY=G/'joint931'
FRACTIONS=[.9,.75,.5,.35,.2,0.]
ACTION=math.log2(math.comb(14,6)*15*math.comb(13,6)*15)
TOTAL=math.lgamma(84)/math.log(2)+math.log2(83*math.comb(55,26))+27*ACTION

def gate(stage):
    clock('G_'+stage)
    root=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-small_key_gate')
    folder=root/'results/small_key_gate/generated'
    state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip()
    progress=read(folder/'PROGRESS.json')
    row=dict(state=state,progress=progress,result_exists=(folder/'RESULT.json').exists(),label='GATE_STILL_RUNNING',request_submitted=False)
    if row['result_exists'] and state!='running':
        target=D/'gate_collection'/f'{stage}_CERTIFICATE.json'
        target.parent.mkdir(parents=True,exist_ok=True)
        tic=time.monotonic()
        proc=subprocess.run([PY,'-B','scripts/b2_gate_collect928.py','--output',str(target)],capture_output=True,text=True)
        charge('G_collector_'+stage,time.monotonic()-tic)
        row['collector_returncode']=proc.returncode;row['certificate']=pin(target) if target.exists() else None
        if target.exists():
            cert=read(target);row['certified_label']=cert.get('label');row['agreement']=cert.get('agreement')
            if cert.get('label')=='A27_GATE_PASS' and cert.get('agreement') is True:
                row['submission_eligible']=True
            else:row['label']='GATE_FAILS';row['failing_condition']=cert
        else:row['label']='GATE_FAILS';row['failing_condition']='collector produced no certificate';row['stderr']=proc.stderr[-3000:]
    write(D/f'GATE_{stage.upper()}.json',row)
    print(canon(dict(stage=stage,gate=row['label'],state=state,completed_cases=len(progress.get('completed_cases',[])),current_case=progress.get('current_case'),completed_chunks=progress.get('completed_chunks'))),flush=True)
    return row

def compile_native(source,out):
    tic=time.monotonic()
    try:subprocess.run(['clang++','-O2','-std=c++17',str(source),'-o',str(out)],check=True)
    finally:charge('compile_'+out.name,time.monotonic()-tic)

def stage0():
    clock('stage0_before')
    files=['AGENTS.md','notes/JOINT_PAIRS_20261102.md','notes/ARC_FRONTEND_20261102.md','notes/CRIB_RUNG_20261102.md','notes/B2_EYE_JOB_20261102.md',
      'results/joint_pairs_20261102/joint920.cpp','results/joint_pairs_20261102/controls920.py','results/joint_pairs_20261102/study920.py','results/joint_pairs_20261102/CONTROLS.json','results/joint_pairs_20261102/FRAMING.json',
      'scripts/arc_frontend_source.py','scripts/arc_frontend_engine.py','scripts/arc_frontend_check.py','scripts/arc_frontend_pilot.py',
      'results/map_key_constraints_20261102/POSITIONS.json','results/crib_rung_20261102/FORM.json','results/crib_rung_20261102/FORM.md',
      'results/arc_solver_ladder_20261102/R0PILOT.json','results/arc_solver_ladder_20261102/solver867.cpp','results/arc_solver_ladder_20261102/source_sampler867.cpp','results/arc_solver_ladder_20261102/SOURCE_RECIPE.json',
      'results/arc_solver_ladder_20261102/common867.py','results/arc_solver_ladder_20261102/run867.py','results/arc_solver_ladder_20261102/source867.py','results/arc_solver_ladder_20261102/physical867.py',
      'results/crib_rung_20261102/pins/sampler867.py','results/crib_rung_20261102/independent916.py','results/arc_frontend_20261102/STAGE0.json',
      'results/small_key_longjob_20261102/READABILITY_V3.md','scripts/arc_frontend_readability.py',
      'results/small_key_longjob_20261102/generated/pins/books/text11.txt','results/small_key_longjob_20261102/generated/pins/books/text84.txt','results/small_key_longjob_20261102/generated/pins/books/lm27.npy']
    oldbook=Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
    pins=[pin(ROOT/x) for x in files]+[pin(oldbook)]
    assert next(x for x in pins if x['path'].endswith('READABILITY_V3.md'))['sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    compile_native(ROOT/'results/arc_solver_ladder_20261102/solver867.cpp',G/'solver867')
    tic=time.monotonic()
    subprocess.run(['clang++','-O2','-std=c++17','-shared','-fPIC',str(ROOT/'results/arc_solver_ladder_20261102/source_sampler867.cpp'),'-o',str(G/'source_sampler867.dylib')],check=True)
    charge('compile_R0_sampler',time.monotonic()-tic)
    (G/'source_plan.json').write_bytes((ROOT/'results/arc_solver_ladder_20261102/SOURCE_RECIPE.json').read_bytes())
    sys.path.insert(0,str(ROOT/'results/arc_solver_ladder_20261102'))
    import common867 as c
    c.G=G;c.D=D;c.START=START
    import run867 as rr
    tic=time.monotonic();ip,ap=rr.packet('r0_replay',867100000,0,83,27)
    p=read(ip);p['id']='r0pilot_N83_0';ref=read(ROOT/'results/arc_solver_ladder_20261102/R0PILOT.json')['rows'][0]
    assert c.digest(p)==ref['input_hash']
    t=read(ap);m=rr.mapping(t['key']);z=rr.solve(p,G/'R0_replay.json',5,{a:m[a*83:(a+1)*83] for a in range(27)})
    assert z['status']=='SAT' and z['plaintext']==t['source']['pt'] and z['T']==m
    assert all(PH.encode(t['key'],b)==x for b,x in zip(z['plaintext'],p['cipher']))
    charge('R0_replay_generation_and_solve',time.monotonic()-tic)
    previous=ROOT/'results/arc_frontend_20261102/generated/inputs/ground_membership0.json'
    prior=read(previous);framing=check(prior['cipher']);assert framing['passed'] and framing['relations_passed']==18 and framing['tree_passed']==36
    pins.append(pin(previous));write(D/'PINS.json',dict(files=pins,Eye_read_hash_fit=False,original_R0_input_hash=c.digest(p)))
    write(D/'STAGE0.json',dict(passed=True,R0=dict(characters=1027,exact=True,actions_exact=True,input_sha256=c.digest(p),output=pin(G/'R0_replay.json')),framed_packet=dict(input=pin(previous),**framing),windows=read(ROOT/'results/map_key_constraints_20261102/POSITIONS.json').get('windows')))
    os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    compile_native(G/'joint931.cpp',BINARY)
    clock('stage0_complete',R0=1027,relations=18,openings=36)

def getbooks():
    rows=[]
    for bid in [730,36,160,514]:
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        raw=urllib.request.urlopen(url,timeout=60).read();(G/'books'/f'pg{bid}.txt').write_bytes(raw)
        t=raw.decode('utf-8-sig');t=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*',t,maxsplit=1)[-1]
        t=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',t,maxsplit=1)[0]
        text=re.sub('[^a-z]+',' ',t.lower()).strip();(G/'books'/f'text{bid}.txt').write_text(text)
        rows.append(dict(book=bid,url=url,raw=pin(G/'books'/f'pg{bid}.txt'),normalized=pin(G/'books'/f'text{bid}.txt')))
    write(D/'BOOKS.json',rows)

def freeze():
    clock('stage1_before');getbooks()
    exclude=read(ROOT/'results/b2_eye_job_20261102/PILOT_SOURCE.json')['disjoint_exclusion_ids']+[35,161,105,46,145,55,280,829]
    assert not set(exclude)&{730,36,160,514}
    protocol='''# JOINT2 — step931 frozen before fresh synthetic plants

Start 2026-11-02T19:16:20Z; hard awake stop22:46:20Z. Synthetic only; no Eye input read/hash/fit. At most two numerical workers, used serially; total75machine minutes, ladder45machine minutes, calls240seconds including wrappers.

Sources: public Gutenberg730(Oliver Twist),36(The War of the Worlds),160(The Awakening and Selected Short Stories),514(Little Women); raw/normalized hashes in BOOKS.json. Disjoint IDs from917–930 known plant/H/null books are explicitly in EXCLUSIONS.json, including all928 exclusions,35,161,105,46,145,55,280,829 Steps929/930 have no delivered paths at freeze; SOURCE_DISJOINTNESS remains explicitly pending until their public source receipts can be checked at close. No book substitution is allowed after freeze; overlap or unresolved mandatory disjointness withholds scientific credit. Book IDs, not author identities, define disjointness. No source selection by readability or solver result. These are natural word-aligned prose windows followed by924's exact copied-field/context projection, hence segmented prose with potentially broken seams, not intact coherent documents. No Gibbs fill.

Builder: copy924 draw(), including3preceding context letters on each passage and its opening-tree recursion. Each source/key packet must independently pass all18ciphertext equality-matrix isomorphs and36exact opening forks BEFORE any solver receives it. At most2outer redraws with seed+10000000*retry, each failure logged; third failure FAILED_CONTROL. Internal924 source-fork selection retries are recorded separately. No reading/grade threshold drives redraw.

Null kernel:924's independent different-passage legal I_ARC encryption, same repaired source plan and dimensions. Null supplied key records come from plant0, not null's generating key, replacing924's supplied donor crib since this task forbids plaintext cribs. Certify18/18,36/36,no adjacent doubles,legal key/full physical roundtrip on actual null. No parent histogram or literal opening-value invariant is promised by this kernel. IMPORTANT: the legal I_ARC null has an existential full key at f=0; emptiness is an operational negative control of this capped search, not a theorem that it is outside the model. Any searched null SAT is FAILED_CONTROL as directed. Its full-supply own-key membership is diagnostic only, not a searched null arm.

Seeds:prepilot931010000/book160;control931020000/book514;plant0 931030000/book730;plant1 931030001/book36;null931730000/book514. Key seed=source seed+931000000000. Seal all3main truth files and input hashes before ladder calls; solver subprocesses read only the input and supplied records. Same-author procedural separation, not OS isolation.

Engine selection: one fresh framed prepilot plant, same f=.9 packet. Compare byte-identical920P874 joint native core plus constrained outer bank enumeration against924exactJOINT SMT with partial-record equalities.240s each,10min prepilot ceiling. Rank valid SAT before UNSAT before UNKNOWN (plant UNSAT is FAILED_CONTROL), then smaller complete-call wall; ties prefer P874. Fix chosen engine and code hashes before main ladder. No tuning after first ladder call.

Key variable unit:83deck-position label records,27ordered cyclic reader-site records,27complete per-letter action-map records. For each family, independently permute indices with fixed seed931900001+family number; supply first floor(f*family size), nested across f=.9,.75,.5,.35,.2,0. Actions are whole legal 3+3 matching maps, not83independent cells. No plaintext variable is supplied. Bits are reference counts: labels log2((83-known_labels)!), bank log2(number of independent ordered cyclic banks consistent with fixed reader ranks), actions unknown_records*log2(C(14,6)*15*C(13,6)*15). Total is their sum; this intentionally conservative reference ignores additional bank restrictions implied by supplied action support, so it is NOT joint posterior entropy. Supplied bits=full reference minus remaining reference; report family counts and both quantities.

P874 searches all compatible banks in lexicographic origin/positive-gap order, excluding banks incompatible with supplied action supports; for each bank, two exhaustive root-decision cubes. Each atomic cube gets at most120seconds or remaining call time; capped cubes are UNKNOWN and are never UNSAT. Persistent hash-addressed completed cubes, including timed UNKNOWN receipts, are reused on replay. A call stops on first SAT, or cap; UNSAT only if all legal banks and both cubes exhausted. SMT uses same equality classes/known records and one thread, cap includes build.

Controls before ladder: full supplied-key latent-plaintext P874 SAT and independent re-encryption; dropped class/shifted passage input faults and broken physical propagation through production final validator; checkpoint replay must reuse finished cubes without search. Controls failing -> FAILED_CONTROL.

Ladder schedule point-major,plant0/plant1/null at each f;240s/call. Power screen is first two f values(.9,.75). Both plants must have2valid SAT points; if either has fewer, stop remaining ladder as JOINT_WALL(no slope), record lowest solved f. A plant SAT counts solved only after legal key exact physical re-encryption and ciphertext-equivalence to sealed planted text: original planted key and recovered legal key encrypt their respective full texts to exactly the same observed ciphertext; record all residual differences, exact accuracy, and unchanged917v3 readability on complete outputs only. Owner98% gate is NOT evaluated by this supplied-information pilot. True UNSAT or any invalid witness/null SAT -> FAILED_CONTROL.

Forecast, only with at least2solved points per plant: OLS log(max(time,.001)) versus reference unknown bits, separate plant fits and pooled point fit. Point at full unknown reference. Pessimistic slope=max(0,all within-plant secant slopes and fitted slopes), anchored above every solved logtime; extrapolate to full unknown. This is a descriptive extrapolation, not a probabilistic bound or guarantee; UNKNOWN observations are censored and are never included as solve times. If any censored point lower bound exceeds prediction, increase forecasts to that lower bound and flag model inconsistency; no longjob eligibility from an inconsistent fit. Full gate4plants+4nulls cost8*case/2worker seconds; singleEye+4matched nulls cost5*case/2worker seconds. Use same forecast case cap for nulls. No slope -> no finite forecast (not infinity or a7day lower bound).

Labels(first precedence):failed mechanical/null controls FAILED_CONTROL; pins/replay failure BUILD_BLOCKED; no slope or point>7days JOINT_WALL; pessimistic gate<=44h and no fit inconsistency GATE_FITS; point<=48h and pessimistic gate>44h but<=7days LONG_FEASIBLE; remaining uncertainty JOINT_WALL. A48h–7day point or inconsistent extrapolation is conservatively JOINT_WALL, not a new label. Time genuinely preventing required work ->INCOMPLETE. On GATE_FITS only, build/test resumable longjob, freeze4fresh hash-pinned but ungenerated plants and4nulls, draft request only; queue B2(if earned),H3,JOINT. Otherwise no program/live request.

If no slope: run six supplemental family ablations on plant0 at240s maximum, filling one or two missing families from f=.75 while leaving other supplied masks identical; these are diagnostics outside ladder and cannot create slope/gate eligibility. Rank marginal improvements by valid SAT first, then time; censored ties remain unidentifiable. Maximum24machine minutes reserved. Report exactly which family is established, or joint families if isolation fails.

Independent checker: separately written face-position scatter encoder/legal checker, equality-matrix geometry and fresh union-find partitions, reference-count formulas, output seals, all residual differences, and OLS/secants refitted from raw receipts. Any disagreement FAILED_CONTROL. Historical pins checked again. Gate status checked start/close without waiting; collector928 only on finished RESULT and inactive state; request928 bytes unchanged only on formally certified A27_GATE_PASS after commit/push.
'''
    (D/'JOINT2.md').write_text(protocol)
    write(D/'EXCLUSIONS.json',dict(steps=list(range(917,931)),book_ids=sorted(set(exclude)),evidence=['results/b2_eye_job_20261102/PILOT_SOURCE.json','results/arc_frontend_20261102/SOURCES.json','notes/JOINT_PAIRS_20261102.md','notes/H3_FULLKEY_20261102.md','notes/MARATHON59_DECODE_20261102.md'],unavailable_steps=[929,930],scope='929/930 not yet delivered in origin main at freeze; no claims about unseen source IDs; new book disjointness rechecked against later deliveries at close'))
    write(D/'FREEZE.json',dict(protocol=pin(D/'JOINT2.md'),books=pin(D/'BOOKS.json'),before_any_fresh_plant=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    clock('stage1_complete')

@lru_cache(None)
def bank_count(items,n=83,a=27):
    fixed=dict(items);total=0
    for origin in ([fixed[0]] if 0 in fixed else range(n)):
        rel={j:(v-origin)%n for j,v in fixed.items()}
        if any(v<2*j or v>n-2*(a-j) for j,v in rel.items() if j) or rel.get(0,0)!=0:continue
        anchors=sorted({0:0,a:n,**rel}.items());ways=1
        for (j,x),(k,y) in zip(anchors,anchors[1:]):
            steps=k-j;slack=y-x-2*steps
            if slack<0:ways=0;break
            ways*=math.comb(slack+steps-1,steps-1)
        total+=ways
    return total

def supplied(key,f):
    fixed={};counts={}
    for family,n in [('D',83),('read',27),('actions',27)]:
        order=list(range(n));random.Random(931900001+['D','read','actions'].index(family)).shuffle(order)
        ids=order[:int(f*n)];counts[family]=len(ids)
        values=key[family] if family!='actions' else [maps(key)[j*83:(j+1)*83] for j in range(27)]
        fixed[family+'_partial']={str(j):values[j] for j in ids}
    bc=bank_count(tuple(sorted((int(j),v) for j,v in fixed['read_partial'].items())))
    bitparts=dict(labels=math.lgamma(84-counts['D'])/math.log(2),bank=math.log2(bc),actions=(27-counts['actions'])*ACTION)
    return fixed,dict(f=f,supplied_counts=counts,unknown_bits=sum(bitparts.values()),supplied_bits=TOTAL-sum(bitparts.values()),full_unknown_bits=TOTAL,unknown_bits_by_family=bitparts,compatible_banks_before_action_support=str(bc))

def fresh(ident,index,seed):
    from joint_passages_v2_931_source import packet
    events=[]
    for retry in range(3):
        try:
            p,t=packet(ident,index,seed+10000000*retry);p['crib']=[[-1]*n for n in L]
            p['class_digest']=digest(input_plan(p));write(G/'inputs'/f'{ident}.json',p)
            t['input_digest']=digest(p);write(G/'answers'/f'{ident}.json',t)
            audit=check(p['cipher']);assert audit['passed'] and audit['relations_passed']==18 and audit['tree_passed']==36
            events.append(dict(retry=retry,seed=seed+10000000*retry,passed=True,internal_source_attempts=t['source']['attempts']))
            write(G/f'{ident}_construction.json',events);return p,t
        except (AssertionError,RuntimeError) as e:
            events.append(dict(retry=retry,seed=seed+10000000*retry,passed=False,reason=str(e)))
            write(G/f'{ident}_construction.json',events)
    raise RuntimeError('FAILED_CONTROL: more than2redraws')

def equations(p):
    eq=[]
    for i,j,f in p['tree']:eq.extend((i,t,j,t) for t in range(f))
    for h in p['passages']:eq.extend((h['i'],h['start']+t,h['j'],h['other_start']+t) for t in range(h['length']))
    return eq

def eqhash(p):
    lens=list(map(len,p['cipher']));off=[sum(lens[:i]) for i in range(len(lens))];cs=list(range(sum(lens)))
    for b,t,c,u in equations(p):
        x,y=cs[off[b]+t],cs[off[c]+u];cs=[x if v==y else v for v in cs]
    h=1469598103934665603
    for c in cs:h=((h^(c+1))*1099511628211)&((1<<64)-1)
    return str(h)

def banks(fixed,n=83,a=27):
    known={int(j):v for j,v in fixed['read_partial'].items()}
    for origin in ([known[0]] if 0 in known else range(n)):
        rel={j:(v-origin)%n for j,v in known.items()}
        if rel.get(0,0)!=0:continue
        def extend(row):
            j=len(row)
            if j==a:
                yield [(origin+x)%n for x in row];return
            lo=row[-1]+2;hi=n-2*(a-j)
            if j in rel:lo=max(lo,rel[j]);hi=min(hi,rel[j])
            future=[(k,v) for k,v in rel.items() if k>j]
            if future:hi=min(hi,min(v-2*(k-j) for k,v in future))
            for x in range(lo,hi+1):yield from extend(row+[x])
        yield from extend([0])

def compatible_actions(fixed,bank):
    X=set(sorted(bank)[:14]);Y=set(q for q in range(83) if q not in bank);Y=set(sorted(Y)[:13])
    for row in fixed['actions_partial'].values():
        for p,q in enumerate(row):
            if p!=q and not ((p in X and q in X) or (p in Y and q in Y)):return False
    return True

def core(p,bank,fixed,cap,tag,cube=-1,binary=None,expected=None):
    validate_input(p,expected or p['class_digest'])
    deck=[fixed['D_partial'].get(str(j),-1) for j in range(83)]
    X=sorted(bank)[:14];Y=[q for q in range(83) if q not in bank][:13]
    T=[-1 if q in X+Y else q for _ in range(27) for q in range(83)]
    for j,row in fixed['actions_partial'].items():T[int(j)*83:(int(j)+1)*83]=row
    work=G/'native';work.mkdir(exist_ok=True);ip=work/f'{tag}.txt';op=work/f'{tag}.json'
    eq=equations(p)
    lines=[f'83 27 9 {cap} {p["solver_seed"]} 3 {cube}',' '.join(map(str,bank)),' '.join(map(str,deck)),' '.join(map(str,T))]
    lines += [str(len(row))+' '+' '.join(map(str,row)) for row in p['cipher']]
    lines += [f'1 {len(eq)} 0 0 0']+[' '.join(map(str,e)) for e in eq]
    ip.write_text('\n'.join(lines)+'\n');tic=time.monotonic()
    proc=subprocess.Popen([str(binary or BINARY),str(ip),str(op)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        _,err=proc.communicate(timeout=max(.1,cap)+1)
        if proc.returncode:raise RuntimeError((proc.returncode,err))
        z=read(op)
    except subprocess.TimeoutExpired:
        proc.terminate();proc.communicate(timeout=5)
        z=dict(status='UNKNOWN',seconds=time.monotonic()-tic,nodes=0,external_cap=True,eqhash=eqhash(p))
    assert z['eqhash']==eqhash(p),'native dropped/shifted equality class'
    z['wrapper_seconds']=time.monotonic()-tic
    if z['status']=='SAT':
        X=set(sorted(bank)[:14]);sw=[]
        for j in range(27):
            row=z['T'][j*83:(j+1)*83];pairs=[[q,v] for q,v in enumerate(row) if v>q]
            sw.append([v for v in pairs if v[0] in X]+[v for v in pairs if v[0] not in X])
        key=dict(N=83,A=27,D=z['D'],read=bank,X=sorted(X),Y=Y,swaps=sw)
        verify(p,key,z['plaintext']);z['key']=key
    return z

def solveP(p,cap,namespace,replay_guard=False):
    tic=time.monotonic();fixed=p['fixed'];folder=G/'cubes'/namespace;folder.mkdir(parents=True,exist_ok=True)
    validate_input(p,p['class_digest']);nodes=0;new=0;reused=0;tests=0;censored=False;witness=None;finished=[]
    for bank in banks(fixed):
        if time.monotonic()-tic>=cap:break
        if not compatible_actions(fixed,bank):continue
        tests+=1
        for cube in (0,1):
            commitment=dict(packet=digest(p),bank=bank,cube=cube,binary=pin(BINARY)['sha256'])
            path=folder/(digest(commitment)+'.json')
            if path.exists():
                z=read(path);assert z['commitment']==commitment;reused+=1
            else:
                if replay_guard:raise AssertionError('finished cube repeated')
                left=cap-(time.monotonic()-tic)-.1
                if left<=0:break
                z=core(p,bank,fixed,min(120,left),namespace+f'_b{tests}_c{cube}',cube)
                z['commitment']=commitment;write(path,z);new+=1
            nodes+=z.get('nodes',0);finished.append(pin(path));censored|=z['status']=='UNKNOWN'
            if z['status']=='SAT':witness=z;break
            if time.monotonic()-tic>=cap-.1:break
        if witness or time.monotonic()-tic>=cap-.1:break
    else:
        status='UNKNOWN' if censored else 'UNSAT'
        return dict(status=status,seconds=time.monotonic()-tic,nodes=nodes,bank_tests=tests,new_cubes=new,reused_cubes=reused,cubes=finished,key=None,plaintext=[])
    return dict(status='SAT' if witness else 'UNKNOWN',seconds=time.monotonic()-tic,nodes=nodes,bank_tests=tests,new_cubes=new,reused_cubes=reused,cubes=finished,key=witness.get('key') if witness else None,plaintext=witness.get('plaintext',[]) if witness else [])

def call(p,engine,cap,tag):
    clock('call_before',tag=tag,engine=engine,cap=cap)
    ip=G/'inputs'/f'{tag}.json';op=G/'outputs'/f'{tag}.json';write(ip,p)
    tic=time.monotonic()
    if engine=='P874':z=solveP(p,cap,tag)
    else:
        proc=subprocess.Popen([PY,'-B',str(ROOT/'scripts/joint_passages_v2_931_engine.py'),str(ip),str(op),'--cap',str(cap-1)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            _,err=proc.communicate(timeout=cap)
            if proc.returncode:raise RuntimeError((proc.returncode,err))
            z=read(op)
        except subprocess.TimeoutExpired:
            proc.terminate();proc.communicate(timeout=5);z=dict(status='UNKNOWN',nodes=0,external_cap=True,key=None,plaintext=[])
    elapsed=time.monotonic()-tic;charge('call_'+tag,elapsed);z['seconds']=elapsed;z.update(id=tag,engine=engine,input=pin(ip));write(op,z)
    clock('call_complete',tag=tag,status=z['status'],seconds=elapsed,nodes=z.get('nodes'))
    return z

def prepilot():
    clock('prepilot_before');p,t=timed('prepilot_source',lambda:fresh('prepilot',2,931010000))
    fixed,meta=supplied(t['key'],.9);p['fixed']=fixed;rows=[]
    for engine in ['P874','SMT']:
        z=call(p,engine,240,'prepilot_'+engine)
        if z['status']=='UNSAT':raise AssertionError('FAILED_CONTROL: prepilot plant UNSAT')
        if z['status']=='SAT':verify(p,z['key'],z['plaintext'])
        rows.append(dict(engine=engine,status=z['status'],seconds=z['seconds'],output=pin(G/'outputs'/f'prepilot_{engine}.json'),**meta))
    selected=min(rows,key=lambda r:(0 if r['status']=='SAT' else 1,r['seconds'],r['engine']!='P874'))['engine']
    write(D/'ENGINE.json',dict(selected=selected,rows=rows,one_plant_one_point=True))
    clock('prepilot_complete',selected=selected)

def controls():
    clock('stage2_before')
    tic=time.monotonic();bank_checks=[]
    for n,a in [(6,2),(7,2),(8,3),(9,3)]:
        oracle=[]
        for subset in itertools.combinations(range(n),a):
            if any((q+1)%n in subset for q in subset):continue
            oracle.extend(tuple(subset[j:]+subset[:j]) for j in range(a))
        for known_count in range(a+1):
            for example in oracle[:5]:
                ids=random.Random(931+n*10+a+known_count).sample(range(a),known_count)
                part={str(j):example[j] for j in ids};fixed0=dict(read_partial=part)
                expected={r for r in oracle if all(r[int(j)]==v for j,v in part.items())}
                actual=list(map(tuple,banks(fixed0,n,a)))
                assert len(actual)==len(set(actual)) and set(actual)==expected
                counted=bank_count(tuple(sorted((int(j),v) for j,v in part.items())),n,a)
                assert counted==len(expected)
                bank_checks.append(dict(N=n,A=a,known=known_count,banks=counted,passed=True))
    charge('partial_bank_finite_checks',time.monotonic()-tic)
    p,t=timed('control_source',lambda:fresh('control',3,931020000));fixed,meta=supplied(t['key'],1.);p['fixed']=fixed
    z=call(p,'P874',30,'control_full');assert z['status']=='SAT' and z['plaintext']==t['source']['pt']
    faults=[]
    for label in ['dropped_class','shifted_passage']:
        q=copy.deepcopy(p)
        if label=='dropped_class':q['passages']=q['passages'][:-1]
        else:q['passages'][-1]['other_start']+=1
        try:core(q,t['key']['read'],fixed,5,'fault_'+label,expected=p['class_digest']);raise RuntimeError('fault escaped')
        except AssertionError as e:faults.append(dict(fault=label,label='FAILED_CONTROL',reason=str(e),production_input_validator=True))
    mutant=G/'broken931.cpp';text=(G/'joint931.cpp').read_text();assert 'p=(p+N-1)%N;' in text
    mutant.write_text(text.replace('p=(p+N-1)%N;','p=(p+N-2)%N;'));compile_native(mutant,G/'broken931')
    try:
        bad=timed('broken_rule',lambda:core(p,t['key']['read'],fixed,10,'fault_broken',binary=G/'broken931'))
        assert bad['status']=='SAT','true supplied control is not SAT'
        raise RuntimeError('fault escaped')
    except AssertionError as e:faults.append(dict(fault='broken_propagation',label='FAILED_CONTROL',reason=str(e),production_final_validator=True))
    snap=[pin(Path(x['path'])) for x in z['cubes']];tic=time.monotonic();zz=solveP(p,30,'control_full',True);charge('checkpoint_replay',time.monotonic()-tic)
    assert zz['status']=='SAT' and zz['new_cubes']==0 and zz['reused_cubes']>=1
    assert snap==[pin(Path(x['path'])) for x in z['cubes']]
    write(D/'CONTROLS.json',dict(passed=True,partial_bank_finite_checks=bank_checks,full_supply=dict(status='SAT',characters=1027,exact=True,output=pin(G/'outputs/control_full.json')),faults=faults,resume=dict(new_cubes=0,reused_cubes=zz['reused_cubes'],bytes_unchanged=True)))
    clock('stage2_complete')

def prepare():
    clock('stage3_prepare_before');assert read(D/'CONTROLS.json')['passed']
    rows=[];donor=None
    for ident,index,seed in [('plant0',0,931030000),('plant1',1,931030001),('null',3,931730000)]:
        p,t=timed('main_source_'+ident,lambda:fresh(ident,index,seed))
        if ident=='plant0':donor=t['key']
        k=donor if ident=='null' else t['key']
        masks=[]
        for f in FRACTIONS:
            fixed,meta=supplied(k,f);q=copy.deepcopy(p);q['fixed']=fixed;tag=ident+'_f'+str(f).replace('.','p');ip=G/'inputs'/f'{tag}.json';write(ip,q)
            masks.append(dict(id=tag,input=pin(ip),**meta))
        invariant=dict(framing=check(p['cipher']),no_doubles=all(x!=y for row in p['cipher'] for x,y in zip(row,row[1:])),legal_roundtrip=all(PH.encode(t['key'],b)==c for b,c in zip(t['source']['pt'],p['cipher'])))
        rows.append(dict(id=ident,book=t['source']['book'],source_seed=t['source']['seed'],truth=pin(G/'answers'/f'{ident}.json'),input=pin(G/'inputs'/f'{ident}.json'),masks=masks,invariants=invariant))
    write(D/'INPUTS.json',dict(rows=rows,truth_sealed_before_first_ladder=True,engine=read(D/'ENGINE.json')['selected']))
    code=list((ROOT/'scripts').glob('joint_passages_v2_931*.py'))
    write(D/'LADDER_FREEZE.json',dict(protocol=pin(D/'JOINT2.md'),code=[pin(x) for x in code],native=pin(G/'joint931.cpp'),inputs=pin(D/'INPUTS.json'),engine=pin(D/'ENGINE.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    clock('stage3_prepare_complete',packets=3)

def grade(z,truth):
    if z['status']!='SAT':return dict(valid=False)
    p=read(z['input']['path']);t=read(truth);verify(p,z['key'],z['plaintext'])
    target=t['source']['pt'];ct=p['cipher'];orig=all(PH.encode(t['key'],x)==y for x,y in zip(target,ct))
    recovered=all(PH.encode(z['key'],x)==y for x,y in zip(z['plaintext'],ct));assert orig and recovered
    diffs=[[b,j,u,v] for b,(x,y) in enumerate(zip(target,z['plaintext'])) for j,(u,v) in enumerate(zip(x,y)) if u!=v]
    from joint_passages_v2_931_readability import readability
    return dict(valid=True,correct=1027-len(diffs),characters=1027,differences=diffs,equivalence_certified=True,reencryption=True,readability=readability(z['plaintext']))

def ladder():
    clock('stage3_before');initial=used();meta=read(D/'INPUTS.json');engine=meta['engine'];rows=[];stop=None
    for fi,f in enumerate(FRACTIONS):
        for packet in meta['rows']:
            job=packet['masks'][fi]
            remaining=2700-(used()-initial)-2
            if remaining<=0:stop='45 machine minute ladder limit';break
            z=call(read(job['input']['path']),engine,min(240,remaining),job['id'])
            rows.append(dict(case=packet['id'],output=pin(G/'outputs'/f'{job["id"]}.json'),status=z['status'],seconds=z['seconds'],nodes=z.get('nodes',0),**job))
            write(D/'LADDER_CHECKPOINT.json',dict(rows=rows,graded=False));assert used()-initial<2700
        if stop:break
        if fi==1:
            counts={c:sum(r['case']==c and r['status']=='SAT' for r in rows) for c in ['plant0','plant1']}
            if min(counts.values())<2:stop='power: fewer than two solved points for both plants';break
    write(D/'OUTPUT_SEAL.json',dict(outputs=[r['output'] for r in rows],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_truth_grading=True))
    for r in rows:
        t=next(p['truth']['path'] for p in meta['rows'] if p['id']==r['case']);z=read(r['output']['path'])
        r['grade']=grade(z,t) if r['case']!='null' else dict(valid=z['status']=='SAT',null_sat=z['status']=='SAT')
    failed=any((r['case']=='null' and r['status']=='SAT') or (r['case']!='null' and (r['status']=='UNSAT' or (r['status']=='SAT' and not r['grade']['valid']))) for r in rows)
    write(D/'LADDER.json',dict(rows=rows,stop=stop,failed_control=failed,seconds=used()-initial,all_outputs_sealed_before_truth_grading=True))
    clock('stage3_complete',stop=stop,failed_control=failed)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['gate_start','gate_close','stage0','freeze','prepilot','controls','prepare','ladder']);a=ap.parse_args()
    {'gate_start':lambda:gate('start'),'gate_close':lambda:gate('close'),'stage0':stage0,'freeze':freeze,'prepilot':prepilot,'controls':controls,'prepare':prepare,'ladder':ladder}[a.stage]()
