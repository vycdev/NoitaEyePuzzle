"""Synthetic joint-passage experiment. Inputs, truth and durable cubes separated."""
from pins920 import *
import itertools, random, ctypes as C, types, math, collections, copy, resource
import numpy as np
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i]) for i in range(10)]
ABC='abcdefghijklmnopqrstuvwxyz '
def read(p):return json.loads(pathlib.Path(p).read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def atomic(p,x):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');dump(q,x);q.replace(p)
def charge(stage,seconds):
    p=D/'MACHINE.jsonl';used=sum(json.loads(x)['seconds'] for x in p.read_text().splitlines()) if p.exists() else 0
    assert used+seconds<3600,('machine cap',used,seconds)
    with p.open('a') as f:f.write(json.dumps(dict(stage=stage,seconds=seconds,total=used+seconds))+'\n')
def timed(stage,fn):
    tic=time.monotonic()
    try:return fn()
    finally:charge(stage,time.monotonic()-tic)
def framing(passages=True):
    old=read(ROOT/'results/arc_solver_ladder_20261102/SOURCE_RECIPE.json')
    tree=[]
    for i in range(9):
        for j in range(i+1,9):
            f=next(t for t in range(min(L[i],L[j])) if old['ids'][OFF[i]+t]!=old['ids'][OFF[j]+t])
            tree.append((i,j,f))
    eq=[(i,t,j,t) for i,j,f in tree for t in range(f)]
    if passages:
        for p in read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']:
            eq += [(p['i'],p['start']+k,p['j'],p['other_start']+k) for k in range(p['length'])]
    return eq,tree
def partition(lengths,eq):
    offsets=[sum(lengths[:i]) for i in range(len(lengths)+1)];classes=list(range(sum(lengths)))
    for b,t,c,u in eq:
        x,y=classes[offsets[b]+t],classes[offsets[c]+u]
        classes=[x if v==y else v for v in classes]
    return classes
def eqhash(lengths,eq):
    h=1469598103934665603
    for c in partition(lengths,eq):h=((h^(c+1))*1099511628211)&((1<<64)-1)
    return str(h)
def plan(passages=True):
    eq,tree=framing(passages);cs=partition(L,eq);gs=collections.defaultdict(list)
    for i,c in enumerate(cs):gs[c].append(i)
    groups=list(gs.values());lookup={c:i for i,c in enumerate(gs)};ids=[lookup[c] for c in cs]
    neq=sorted(set(tuple(sorted((ids[OFF[i]+f],ids[OFF[j]+f]))) for i,j,f in tree))
    assert all(x!=y for x,y in neq)
    return dict(ids=ids,groups=groups,neq=neq,clauses=[])
def source_setup():
    sys.path.insert(0,str(ROOT/'results/arc_solver_ladder_20261102'))
    import common867 as c
    c.G=G;c.D=D;c.START=datetime.datetime.fromisoformat(START)
    import source867 as s
    # common867's read-only import installs its historical TMPDIR. Restore the
    # task-local environment before any compiler or numerical child runs.
    os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
    return c,s
def source(seed,index,passages=True):
    c,s=source_setup();s.PLAN=plan(passages)
    return s.draw(seed,index,27)
def target_key(seed):return source_setup()[0].build_key(seed)
def maps(k):
    rows=[]
    for pairs in k['swaps']:
        row=list(range(k['N']))
        for x,y in pairs:row[x],row[y]=row[y],row[x]
        rows+=row
    return rows
def encrypt(k,pt):
    """Literal position scatter, also supports scaled tiny one-swap law."""
    n=k['N'];a=k['A'];T=maps(k);out=[]
    for body in pt:
        pos=[k['D'].index(c) for c in range(n)];tape=[];hist=[]
        for t,x in enumerate(body):
            site=k['read'][(x+sum(v+1 for v in hist[-3:]))%a]
            tape.append(pos.index(site));pos=[(p-1)%n for p in pos]
            if t>=3:pos=[T[hist[t-3]*n+p] for p in pos]
            hist.append(x)
        out.append(tape)
    return out
def decode(k,ct):
    n=k['N'];a=k['A'];out=[];rows=maps(k);bi={p:i for i,p in enumerate(k['read'])}
    for tape in ct:
        deck=k['D'][:];pt=[]
        for t,c in enumerate(tape):
            site=deck.index(c)
            if site not in bi:return None
            x=(bi[site]-sum(v+1 for v in pt[-3:]))%a;pt.append(x)
            deck=deck[1:]+deck[:1]
            if t>=3:
                row=rows[pt[t-3]*n:(pt[t-3]+1)*n];deck=[deck[p] for p in row]
        out.append(pt)
    return out
def legal(k,K=3):
    n=k['N'];a=k['A'];r=k['read'];assert len(set(r))==a
    assert all((p+1)%n not in r for p in r)
    # Read sites are in positive cyclic order, with arbitrary starting origin.
    assert sum((r[(j+1)%a]-r[j])%n for j in range(a))==n
    assert sorted(k['D'])==list(range(n))
    X=sorted(r)[:min(14,a)];Y=[p for p in range(n) if p not in r][:min(13,n-a)]
    for ps in k['swaps']:
        assert len(ps)==2*K and len(set(sum(ps,[])))==4*K
        for pairs,pool in ((ps[:K],X),(ps[K:],Y)):
            assert all(x!=y and x in pool and y in pool for x,y in pairs)
    return True
def key_from(p,z,bank,K=3):
    n=p['N'];X=sorted(bank)[:min(14,p['A'])];rows=[]
    for a in range(p['A']):
        row=z['T'][a*n:(a+1)*n];pairs=[[x,y] for x,y in enumerate(row) if y>x]
        rows.append([v for v in pairs if v[0] in X]+[v for v in pairs if v[0] not in X])
    k=dict(N=n,A=p['A'],read=bank,D=z['D'],swaps=rows);legal(k,K);return k
def verify(p,z,bank,K=3):
    assert z['eqhash']==eqhash(list(map(len,p['cipher'])),p['eq']), 'executed equality partition differs'
    if z['status']!='SAT':return None
    k=key_from(p,z,bank,K);pt=z['plaintext']
    assert list(map(len,pt))==list(map(len,p['cipher']))
    assert encrypt(k,pt)==p['cipher'] and decode(k,p['cipher'])==pt
    assert all(pt[b][t]==pt[c][u] for b,t,c,u in p['eq'])
    assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in p.get('tree',[]))
    return k
def core(p,bank,deck,cap,cube=-1,known=None,enum=False,K=3,tag='core',binary=None,expected=None):
    n=p['N'];a=p['A'];X=sorted(bank)[:min(14,a)];Y=[x for x in range(n) if x not in bank][:min(13,n-a)]
    T=[-1 if p in X+Y else p for _ in range(a) for p in range(n)]
    for letter,row in (known or {}).items():T[letter*n:(letter+1)*n]=row
    ip=G/'native'/f'{tag}.txt';op=ip.with_suffix('.json');ip.parent.mkdir(exist_ok=True)
    lines=[f'{n} {a} {len(p["cipher"])} {cap} {p.get("solver_seed",920)} {K} {cube}',
           ' '.join(map(str,bank)),' '.join(map(str,deck)),' '.join(map(str,T))]
    lines += [str(len(body))+' '+' '.join(map(str,body)) for body in p['cipher']]
    lines += [f'1 {len(p["eq"])} 0 {int(enum)} 0']+[' '.join(map(str,e)) for e in p['eq']]
    ip.write_text('\n'.join(lines)+'\n');tic=time.monotonic()
    proc=subprocess.Popen([str(binary or G/'joint920'),str(ip),str(op)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        _,err=proc.communicate(timeout=max(.1,cap)+2)
        if proc.returncode:raise RuntimeError((proc.returncode,err))
        z=read(op)
    except subprocess.TimeoutExpired:
        proc.terminate();proc.communicate(timeout=5)
        z=dict(status='UNKNOWN',seconds=time.monotonic()-tic,nodes=0,external_cap=True,eqhash=eqhash(list(map(len,p['cipher'])),p['eq']))
        # Interrupted native run has no completed output; its entire cube remains unknown.
    charge('native_'+tag,time.monotonic()-tic)
    if z['status']=='SAT' or not z.get('external_cap'):
        audit=copy.deepcopy(p);audit['eq']=p['eq'] if expected is None else expected
        verify(audit,z,bank,K)
    return z
def banks(n,a,firsts=None):
    # Independent bank subsets and every cyclic origin, independently of the
    # positive-gap iterator used by the production J3 controller below.
    for ss in itertools.combinations(range(n),a):
        if any((p+1)%n in ss for p in ss):continue
        for j in range(a):
            row=list(ss[j:]+ss[:j])
            if firsts is None or row[0] in firsts:yield row
def gapbanks(n,a,firsts):
    def extend(seq,last):
        if len(seq)==a:
            if last<=n-2:yield seq
            return
        remain=a-len(seq)-1
        for x in range(last+2,n-1-2*remain):yield from extend(seq+[x],x)
    for first in firsts:
        for rel in extend([0],0):yield [(first+x)%n for x in rel]
def cube(p,rung,number,cap,tag,known=None,pinned_deck=None,pinned_bank=None,K=3,enum=False):
    tic=time.monotonic();n=p['N'];a=p['A'];totalnodes=0;banktests=0;witness=None
    deck=pinned_deck if pinned_deck is not None else p['D'] if rung in ('J1','R1') else [-1]*n
    if pinned_bank is not None:bs=[pinned_bank]
    elif rung=='J3':bs=gapbanks(n,a,range(0,(n+1)//2) if number==0 else range((n+1)//2,n))
    else:bs=[p['read']]
    exhausted=True;last=None;allsolutions=0
    for bank in bs:
        left=cap-(time.monotonic()-tic)
        if left<=.01:exhausted=False;break
        rootcube=number if rung!='J3' and pinned_bank is None else -1
        z=core(p,bank,deck,left,cube=rootcube,known=known,enum=enum,K=K,tag=tag+f'_bank{banktests}')
        last=z;totalnodes+=z['nodes'];banktests+=1;allsolutions+=z.get('solutions',0)
        if z['status']=='SAT':
            if witness is None:witness=dict(result=z,bank=bank)
            if not enum:break
        if z['status']=='UNKNOWN':exhausted=False;break
    status=('UNKNOWN' if enum and not exhausted else 'SAT' if witness else 'UNSAT' if exhausted else 'UNKNOWN')
    return dict(status=status,seconds=time.monotonic()-tic,nodes=totalnodes,bank_tests=banktests,solutions=allsolutions,
                max_prefix=last.get('max_prefix',0) if last else 0,max_depth=last.get('max_depth',0) if last else 0,
                eq_conflicts=last.get('eq_conflicts',0) if last else 0,witness=witness,cube=number,depth=1)
def wrong_setup():
    # Relocate committed K_N1 implementation without invoking historical setup
    # or any historical writer. All dynamic libraries live under this task.
    common=types.ModuleType('common920K');common.__dict__.update(globals());common.C=C
    common.seed=lambda *x:int(digest([905,*x])[:16],16)
    common.copy=copy
    def load(name,rel):
        m=types.ModuleType(name);m.__file__=str(ROOT/rel)
        sys.modules['common878']=sys.modules['common879']=common
        exec(compile((ROOT/rel).read_bytes(),str(ROOT/rel),'exec'),m.__dict__);return m
    path=G/'native879.dylib'
    if not path.exists():subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'results/threaded_ancestry_20261102/native879.cpp'),'-o',str(path)],check=True)
    return load('K920','results/threaded_ancestry_20261102/laws879.py'),load('D920','results/threaded_ancestry_20261102/decoder879.py')
def wrong_cipher(pt,key,seed):
    K,DEC=wrong_setup();r=random.Random(seed);extra=[p for p in range(83) if p not in key['read']];r.shuffle(extra)
    base=dict(deck=key['D'],read=key['read'],S=[(p+1)%83 for p in range(83)],regionF=key['read']+extra[:14],regionN=extra[14:],factor='110')
    k=K.build(base,r.randrange(1<<32),'110','W');assert not k.get('not_built')
    k['tape_hash']=digest([k['S'],k['read'],k['actions'],k['tapes']]);k=K.configure(k,3,3);K.audit(k)
    ct=[]
    for b in pt:
        c,ng,ns=K.encode(k,b);assert DEC.decode(c,k)==(b,ng,ns);ct.append(c)
    return ct,k
def make_cohort(label,seeds,indices,with_nulls=True):
    folders=G/label;inp=folders/'inputs';ans=folders/'truth';inp.mkdir(parents=True,exist_ok=True);ans.mkdir(exist_ok=True)
    rows=[];eq,tree=framing(True)
    for j,(seed,index) in enumerate(zip(seeds,indices)):
        src=timed('source_'+label,lambda:source(seed,index));k=target_key(seed+920000000000);ct=encrypt(k,src['pt'])
        variants=[('plant',ct,src['pt'],k)]
        if with_nulls:
            broken=timed('nullsource_'+label,lambda:source(seed+700000,index,False))
            # Keep the exact plant opening ciphertext as requested; fresh
            # prefix-only draws fill only positions after the last first fork.
            for b in range(9):
                keep=1+max(f for i,jj,f in tree if b in (i,jj))
                broken['pt'][b][:keep]=src['pt'][b][:keep]
            assert any(broken['pt'][b][t]!=broken['pt'][c][u] for b,t,c,u in eq)
            bc=encrypt(k,broken['pt'])
            assert all(bc[i][:f]==ct[i][:f]==bc[jj][:f] for i,jj,f in tree)
            wc,wk=timed('wrong_machine_'+label,lambda:wrong_cipher(src['pt'],k,seed+900000))
            variants += [('broken',bc,broken['pt'],k),('K_N1',wc,src['pt'],wk)]
        for kind,cipher,pt,key in variants:
            ident=f'{label}_{j}_{kind}';p=dict(id=ident,N=83,A=27,cipher=cipher,D=k['D'],read=k['read'],eq=eq,tree=tree,solver_seed=seed+12345)
            # K_N1 shares its labels/bank with plant by construction.
            atomic(inp/(ident+'.json'),p);atomic(ans/(ident+'.json'),dict(plaintext=pt,key=key,source={x:y for x,y in src.items() if x!='pt'},kind=kind))
            rows.append(dict(id=ident,input=str(inp/(ident+'.json')),truth=str(ans/(ident+'.json')),kind=kind,source_book=src['book'],source_language=src['language'],input_hash=pin(inp/(ident+'.json'))['sha256']))
    atomic(D/(label.upper()+'_INPUTS.json'),dict(rows=rows,sealed_before_solving=True));return rows
def readability(pt):
    """Independent literal implementation of frozen917 A27 final acceptance."""
    folder=ROOT/'results/small_key_longjob_20261102/generated/pins/books'
    ws=[(folder/f'text{b}.txt').read_text().split() for b in (11,84)]
    un=collections.Counter(x for body in ws for x in body);bi=collections.Counter(p for body in ws for p in zip(body,body[1:]));N=sum(un.values());V=len(un);lp=np.load(folder/'lm27.npy')
    score=uni=llr=0.;oov=pairs=ascending=tri=repeat=0
    for b in pt:
        for t in range(3,len(b)):score+=float(lp[((b[t-3]*27+b[t-2])*27+b[t-1])*27+b[t]])
        words=[w for w in ''.join(ABC[x] for x in b).split(' ')[1:-1] if w]
        ts=list(zip(words,words[1:],words[2:]));tri+=len(ts);repeat+=len(ts)-len(set(ts))
        for w in words:
            uni-=math.log((un[w]+.1)/(N+.1*(V+1)));oov+=len(w) if w not in un else 0
        for u,v in zip(words,words[1:]):
            pairs+=1;ascending+=u<=v;p=(un[v]+.1)/(N+.1*(V+1));llr+=math.log((bi[u,v]+p)/(un[u]+1.)/p)
    f=dict(score=score,unigram_plus2_oov=uni+2*oov,llr=llr/max(1,pairs),repeat=repeat/max(1,tri),ascending=ascending/max(1,pairs))
    accepted=score>=-2007.5453470565105 and f['unigram_plus2_oov']<=2076.646370214399 and f['llr']>=-2.5039815487179156 and f['repeat']<=.07380952380952381 and f['ascending']<=.6561797752808989
    return dict(accepted=accepted,features=f)
def prepilot():
    clock('stage1_pre_pilot_before');rows=make_cohort('throwaway_v2',[920010201,920010202],[0,2],False);out=[]
    for i,r in enumerate(rows):
        p=read(r['input']);z=cube(p,'J1',0,30,'throwaway_'+str(i));out.append(z)
        truth=read(r['truth']);m=maps(truth['key']);known={a:m[a*83:(a+1)*83] for a in range(27)}
        control=core(p,p['read'],p['D'],5,known=known,tag='pre_supplied_'+str(i));assert control['status']=='SAT'
        assert z['nodes']>0
    atomic(D/'ENGINE.json',dict(engine='P874 joint equalities + partial initial labels; exhaustive outer bank compositions',selected_before_pilot=True,throwaways=out,protocol_hash=pin(D/'JOINT.md')['sha256']))
    clock('stage1_complete')
def case_arm(r,rung,cap=50):
    p=read(r['input']);p['eq']=framing(False)[0] if rung=='R1' else p['eq']
    if rung in ('J2','J3'):del p['D']
    if rung=='J3':del p['read']
    folder=G/'pilot_outputs'/rung/r['id'];folder.mkdir(parents=True,exist_ok=True)
    rows=[]
    for number in range(2):
        path=folder/f'cube{number}.json'
        if path.exists():z=read(path)
        else:
            z=cube(p,rung,number,cap/2,r['id']+'_'+rung+f'_c{number}');atomic(path,z)
        rows.append(z)
    closed=sum(z['status'] in ('SAT','UNSAT') for z in rows)
    status='SAT' if any(z['status']=='SAT' for z in rows) else 'UNSAT' if closed==2 else 'UNKNOWN'
    lengths=[len(x) for x in p['cipher']]
    fraction=closed/2
    # Only root-space mass: J3's first-site halves differ by one value.
    if rung=='J3':fraction=sum(((p['N']+1)//2 if j==0 else p['N']//2)/p['N'] for j,z in enumerate(rows) if z['status'] in ('SAT','UNSAT'))
    out=dict(id=r['id'],kind=r['kind'],rung=rung,status=status,seconds=sum(z['seconds'] for z in rows),nodes=sum(z['nodes'] for z in rows),cubes_closed=closed,cubes_total=2,cube_fraction_closed=fraction,cube_depth=1,max_prefix=max(z['max_prefix'] for z in rows),max_depth=max(z['max_depth'] for z in rows),eq_conflicts=sum(z['eq_conflicts'] for z in rows),cube_outputs=[pin(folder/f'cube{j}.json') for j in range(2)])
    atomic(folder/'ARM.json',out);return out
def forecast(rows):
    out={}
    for rung in ('J1','J2','J3','R1'):
        rr=[r for r in rows if r['rung']==rung];sec=sum(r['seconds'] for r in rr);closed=sum(r['cubes_closed'] for r in rr)
        rate=closed/(sec/3600) if sec else 0
        # A zero observed rate yields no defensible finite point forecast.
        out[rung]=dict(cubes_closed=closed,seconds=sec,cubes_closed_per_serial_hour=rate,forecast_2worker_hours_4plants4nulls=(16/rate/2 if rate else None),censored=any(r['status']=='UNKNOWN' for r in rr),no_closure_duration_lower_bound_2worker_hours=(sec/len(rr)*8/7200 if rr and not closed else None),plant_solved=sum(r['status']=='SAT' and r['kind']=='plant' for r in rr),plant_n=4)
    finite=out['J3']['forecast_2worker_hours_4plants4nulls']
    label='GATE_FITS' if finite is not None and finite<=44 else 'CLIMB' if out['J1']['plant_solved']>=2 or out['J2']['plant_solved']>=1 else 'JOINT_WALL'
    return dict(label=label,rungs=out,method='cubes closed per serial hour; censored rates cannot establish a finite completion bound; zero-closure durations are lower bounds only')
def pilot():
    assert read(D/'CONTROLS.json')['passed'];assert read(D/'ENGINE.json')['selected_before_pilot']
    clock('stage3_before');rows=make_cohort('pilot',[920030301,920030302,920030303,920030304],[0,2,1,3],True);out=[]
    for rung in ('J1','R1','J2','J3'):
        for r in rows:
            if rung=='R1' and r['kind']!='plant':continue
            z=case_arm(r,rung);out.append(z);atomic(D/'PILOT_CHECKPOINT.json',dict(rows=out,truth_unopened=True));clock(f'pilot_{rung}_{r["id"]}_complete')
    atomic(D/'PILOT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[r['cube_outputs'] for r in out],before_truth=True))
    grades=[]
    for r in out:
        meta=next(v for v in rows if v['id']==r['id']);truth=read(meta['truth']);p=read(meta['input']);accepted=[];accuracies=[]
        if r['rung']=='R1':p['eq']=framing(False)[0]
        for h in r['cube_outputs']:
            z=read(h['path'])
            if z['witness']:
                w=z['witness'];k=verify(p,w['result'],w['bank']);pt=w['result']['plaintext']
                accepted.append(timed('readability',lambda:readability(pt)))
                accuracies.append(sum(x==y for b,bb in zip(pt,truth['plaintext']) for x,y in zip(b,bb))/1027)
        grades.append(dict(r,readable=any(x['accepted'] for x in accepted),readability=accepted,accuracy=max(accuracies) if accuracies else None))
    atomic(D/'PILOT.json',dict(rows=grades,arms=len(grades),outputs_sealed_before_truth=True,cap_seconds=50,requested_ceiling_seconds=600))
    f=forecast(grades);atomic(D/'FORECAST.json',f);clock('stage3_complete_'+f['label'])
if __name__=='__main__':
    if sys.argv[1]=='prepilot':prepilot()
    elif sys.argv[1]=='pilot':pilot()
