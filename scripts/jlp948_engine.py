"""Step931: frozen synthetic supplied-information ladder, no Eye inputs."""
from jlp948_common import *
import argparse, subprocess, random, copy, itertools, collections, urllib.request, re, types
from functools import lru_cache
from jlp948_geometry import check,validate_input,input_plan
from jlp948_smt import encrypt,verify

PY=sys.executable
BINARY=G/'jlp948_native'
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
    previous=ROOT/'results/joint_passages_v2_20261102/generated/inputs/plant0.json'
    prior=read(previous);framing=check(prior['cipher']);assert framing['passed'] and framing['relations_passed']==18 and framing['tree_passed']==36
    pins.append(pin(previous));write(D/'PINS.json',dict(files=pins,Eye_read_hash_fit=False,original_R0_input_hash=c.digest(p)))
    write(D/'STAGE0.json',dict(passed=True,R0=dict(characters=1027,exact=True,actions_exact=True,input_sha256=c.digest(p),output=pin(G/'R0_replay.json')),framed_packet=dict(input=pin(previous),**framing),windows=read(ROOT/'results/map_key_constraints_20261102/POSITIONS.json').get('windows')))
    os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    compile_native(ROOT/'results/joint_pairs_20261102/joint920.cpp',BINARY)
    clock('stage0_complete',R0=1027,relations=18,openings=36)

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
    from jlp948_source import packet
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
        from jlp948_finalize import finalize_domains
        if z.get('root_domains_after'):finalize_domains(z['root_domains_after'],key['D'])
        verify(p,key,z['plaintext']);z['key']=key
    return z

def solveP(p,cap,namespace,replay_guard=False):
    tic=time.monotonic();fixed=p['fixed'];folder=G/'cubes'/namespace;folder.mkdir(parents=True,exist_ok=True)
    validate_input(p,p['class_digest']);nodes=0;new=0;reused=0;tests=0;censored=False;witness=None;finished=[]
    from jlp948_bank import support_banks
    for bank in support_banks(fixed,banks):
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
        proc=subprocess.Popen([PY,'-B',str(ROOT/'scripts/jlp948_smt.py'),str(ip),str(op),'--cap',str(cap-1)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            _,err=proc.communicate(timeout=cap)
            if proc.returncode:raise RuntimeError((proc.returncode,err))
            z=read(op)
        except subprocess.TimeoutExpired:
            proc.terminate();proc.communicate(timeout=5);z=dict(status='UNKNOWN',nodes=0,external_cap=True,key=None,plaintext=[])
    elapsed=time.monotonic()-tic;charge('call_'+tag,elapsed);z['seconds']=elapsed;z.update(id=tag,engine=engine,input=pin(ip));write(op,z)
    clock('call_complete',tag=tag,status=z['status'],seconds=elapsed,nodes=z.get('nodes'))
    return z

