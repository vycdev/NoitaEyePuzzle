"""Separate positive-DP baseline, chart matching search and saved-row rebuild."""
import run910 as R
from run910 import D,G,ROOT,C,BASE,math,statistics,subprocess,collections,itertools
from functools import lru_cache

@lru_cache(None)
def count_prefix(A,req):
    stats=BASE.banks(83,A,5); m=len(req); ns=len(stats)
    types=(C.c_int*(ns*32))(*(v for n,w in stats for v in n))
    pos=(C.c_int*m)(*(p for p,n in req));neg=(C.c_int*m)(*(n for p,n in req));out=C.create_string_buffer(ns*48)
    assert lib.recount908(ns,types,pos,neg,m,out)==0
    partial=sum(w*int(out.raw[i*48:(i+1)*48].split(b'\0')[0]) for i,(_,w) in enumerate(stats))
    return partial*A*math.factorial(83-m)
def prefix(S,machine):
    k=5 if machine=='I_ARC' else 4
    faces=sorted({c for b in S for c in b[:k]}|({b[5] for b in S} if machine=='I_ARC' else set()))
    req=[]
    for c in faces:
        p=sum(1<<t for t in range(k) if any(b[t]==c for b in S))
        n=16 if machine=='I_ARC' and any(b[5]==c for b in S) else 0
        req.append((p,n))
    return faces,tuple(sorted(req))
def merged():
    spans=R.read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']
    groups=collections.defaultdict(list)
    for h in spans: groups[h['i'],h['j'],h['offset']].append((h['start'],h['end']))
    out=[]
    for (i,j,off),intervals in sorted(groups.items()):
        s,e=sorted(intervals)[0]
        for a,b in sorted(intervals)[1:]:
            if a<e:e=max(e,b)
            else:out.append((i,j,s,e,s+off,e+off));s,e=a,b
        out.append((i,j,s,e,s+off,e+off))
    return out
def canonical(values):
    names={}; out=[]
    for c in values:
        if c not in names:names[c]=len(names)
        out.append(names[c])
    return out
def match_search(a,b):
    """DPLL on partial injections, no SAT solver or production encoding."""
    clauses=[set([(a[t],b[t]),(a[t-1],b[t]),(a[t],b[t-1])]) for t in range(1,len(a))]
    f={};g={}
    def visit():
        chosen=None
        for clause in clauses:
            if any(f.get(x)==y for x,y in clause):continue
            avail=[(x,y) for x,y in sorted(clause) if (x not in f or f[x]==y) and (y not in g or g[y]==x)]
            if not avail:return False
            if chosen is None or len(avail)<len(chosen):chosen=avail
        if chosen is None:return True
        for x,y in chosen:
            assert x not in f and y not in g
            f[x]=y;g[y]=x
            if visit():return True
            del f[x];del g[y]
        return False
    return visit()
def chart(S,machine,ws):
    for i,j,s,e,u,v in ws:
        if machine=='I_ARC':
            if canonical(S[i][s+3:e])!=canonical(S[j][u+3:v]):return False
        elif not match_search(S[i][s+2:e],S[j][u+2:v]):return False
    return True
def expected(q,which,ws):
    S=q['S'];machine=q['machine'];A=q['A'];faces,req=prefix(S,machine)
    C0=count_prefix(A,req);lower=upper=C0
    if 'U6_LOCAL' in which and not chart(S,machine,ws):return C0,0,0
    if 'U3_CUT' in which:
        H=111-2*A if machine=='I_ARC' else 56
        times=collections.defaultdict(list)
        for i,j,s,e,u,v in ws:
            for b,lo,hi in [(i,s,e),(j,u,v)]:
                for t in range(lo,hi):
                    if H+t<83 and S[b][t] not in faces:times[S[b][t]].append(t)
        bad=sum(83-H-min(v) for v in times.values())
        denominator=83-len(faces)
        if bad:
            num=C0*max(0,denominator-bad)
            lower=num//denominator+int(num%denominator!=0)
    return C0,lower,upper
def verify_row(e,r):
    return 'PASS' if tuple(map(str,e))==(r['baseline_C1'],r['survivors_lower'],r['survivors_upper']) else 'FAILED_CONTROL'
def summary(rows):
    good=[r for r in rows if int(r['survivors_upper'])>0]
    vals=[]
    for j in ['survivors_upper','survivors_lower']:
        vals.append(statistics.median(math.log2(int(r['baseline_C1']))-math.log2(int(r[j])) for r in good))
    return dict(n=len(rows),zero=sum(int(r['survivors_upper'])==0 for r in rows),median=vals)
def label(rows):
    if any(r.get('true_retained') is False or int(r['survivors_upper'])==0 for r in rows):return 'FAILED_CONTROL'
    lo,hi=summary(rows)['median']
    if lo>=20:return 'MAP_PAYS'
    if hi<=1:return 'MAP_NOTHING'
    if 1<lo and hi<20:return 'MAP_WEAK'
    return 'UNPOWERED'
def run():
    global lib
    R.clock('stage6_before');R.setup()
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(D/'recount_base910.cpp'),'-o',str(G/'recount_base910.dylib')],check=True)
    lib=C.CDLL(str(G/'recount_base910.dylib'));lib.recount908.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
    ws=merged();rows={};nulls={};selected=[];n=collections.Counter()
    for q in R.scan(G/'pilot.jsonl'):
        if q['kind']=='null':
            for cell,v in q['rows'].items():
                for c,r in v.items():nulls.setdefault((q['null_kind'],cell,c),[]).append(r)
            continue
        cell=f"{q['machine']}__{q['A']}"
        for c,r in q['rows'].items():rows.setdefault((cell,c),[]).append(r)
        if n[cell]>=16:continue
        receipts={}
        for c,which in [('U6_LOCAL',['U6_LOCAL']),('U3_CUT',['U3_CUT']),('ALL',['U6_LOCAL','U3_CUT'])]:
            e=expected(q,which,ws);assert verify_row(e,q['rows'][c])=='PASS'
            receipts[c]=list(map(str,e))
        for ciphertext,text in zip(q['S'],q['pt']):
            assert R.OLD.DEC.decode(ciphertext,q['key'])[0]==text
            assert R.OLD.K.encode(q['key'],text)[0]==ciphertext
        selected.append(dict(cell=cell,i=q['i'],counts=receipts));n[cell]+=1
        if n[cell]==16:R.clock('stage6_cell_complete',cell=cell,n=16)
    assert len(n)==4 and all(v==16 for v in n.values())
    pilot=R.read(D/'PILOT.json');cells=sorted(n);rebuilt={}
    for cell in cells:
        rebuilt[cell]={}
        for c in ['U6_LOCAL','U3_CUT','ALL']:
            s=summary(rows[cell,c]);assert s['median']==pilot['plants'][cell][c]['median_increment_bits']
            rebuilt[cell][c]=s
            for kind in ['renamed','literal']:
                zs=sum(int(r['survivors_upper'])==0 for r in nulls[kind,cell,c])
                assert zs==pilot['nulls'][kind][cell][c]['zero']
    stopped=[c for c in ['U6_LOCAL','U3_CUT'] if all(rebuilt[cell][c]['median'][1]<=1 for cell in cells)]
    assert len(stopped)==2 and pilot['continuing_constraints']==[]
    labels={cell:label(rows[cell,'ALL']) for cell in cells};assert labels==pilot['labels']
    main=R.read(D/'MAIN.json');assert main['step_label']=='MAP_NOTHING' and all(v=='MAP_NOTHING' for v in labels.values())
    # Four injected faults traverse the same independent validation/label path.
    r=rows[cells[0],'ALL'][0];e=tuple(int(r[k]) for k in ['baseline_C1','survivors_lower','survivors_upper'])
    bad=dict(r);bad['survivors_lower']=str(e[1]+1)
    faults=[dict(fault='serialized_lower_plus_one',final=verify_row(e,bad))]
    bad=dict(r);bad['survivors_upper']='0';bad['zero']=True
    faults.append(dict(fault='false_zero',final=label([bad])))
    faults.append(dict(fault='false_true_key_retention',final=label([dict(r,true_retained=False)])))
    a=[0,1,0,1,0];b=[0,1,0,1,2]
    ok=match_search(a,b);mutant=canonical(a[1:])==canonical(b[1:])
    faults.append(dict(fault='K_guard_branch_removed',final='FAILED_CONTROL' if ok!=mutant else 'NOT_CAUGHT'))
    assert all(x['final']=='FAILED_CONTROL' for x in faults)
    # Exact pin checks: named historical files only, no broad search/eye read.
    pins=R.read(D/'PINS.json')['inputs'];assert pins==R.pins()
    R.write(D/'RECOUNT.json',dict(passed=True,n=64,plants_per_cell=dict(n),counts=selected,
        baseline_algorithm='Positive site-type subset DP; shares validated905 bank histogram but not signed partition recursion.',
        map_algorithm='Canonical equality words for I_ARC; partial-injection backtracking for K_N1, without production SAT.',
        cut_algorithm='Independent map merge, face/time selection and quotient/remainder integer bound.',
        same_author=True,blind_authorship=False,rebuilt=rebuilt,labels=labels,step_label='MAP_NOTHING',
        all_pilot_rows_rebuilt=True,all_null_zero_rates_rebuilt=True,faults=faults,historical_pins_unchanged=True))
    R.clock('stage6_complete',passed=True,n=64,step_label='MAP_NOTHING')
if __name__=='__main__':
    status='PASS'
    try:run()
    except BaseException as e:status=type(e).__name__+': '+str(e);raise
    finally:R.finish('recount',status)
