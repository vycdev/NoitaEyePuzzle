"""Reproduce the W688 deal and seed/time menu from the repository root."""
import csv
import hashlib
import json
import re
import struct
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
import independent as ii

P,A,S=2147483647,16807,234899046
C=4.656612875e-10
R=Path('results/work/W688')
SIZES=[9,27,30,74,82,83]
STOP=[9,82,83]
RULES=['R','T','F']
# Tuples are (length, number of actual draws on the setup array).
SETUP=[(0,0)]+[(n,k) for n in SIZES for k in (n-1,n)]
assert C.as_integer_ratio()[0]*ii.UNIT==ii.SCALE*C.as_integer_ratio()[1]


def save(name,data):
    (R/name).write_text(json.dumps(data,separators=(',',':'))+'\n')


def digest(data):
    return hashlib.sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest()


def utc(t):
    return subprocess.check_output(['date','-u','-r',str(t),'+%Y-%m-%dT%H:%M:%SZ'],text=True).strip()


def f32(x):
    return struct.unpack('=f',struct.pack('=f',x))[0]


def seed(x,half=False,single=False):
    d=f32(x) if single else float(x)
    if half and d>=P:
        d/=2
    return d


def next_pm(s):
    # Schrage split as used by both local and static generators.
    high,low=divmod(int(s),127773)
    v=16807*low-2836*high
    return v+P if v<=0 else v


def pick(s,i,kind):
    if kind=='R':
        return int(i*(s*C)+0.5)
    if kind=='T':
        return int((i+1)*(s*C))
    if kind=='F':
        return int(f32(i*f32(s*C))+0.5)
    if kind=='Rndm':
        return int(i*f32(s*C)+0.5)
    if kind in ('Math','MathFloor'):
        u=f32(f32(0.9999999)*f32(s*C))
        return int(i*u+0.5) if kind=='Math' else int((i+1)*u)
    if kind=='exact':
        return (i*s+P//2)//P
    if kind=='floor':
        return (i+1)*s//P
    raise ValueError(kind)


def deal(s,n,k,kind):
    a=list(range(n))
    history=[]
    for i in range(n-1,n-1-k,-1):
        s=next_pm(s)
        j=pick(s,i,kind)
        assert 0<=j<=i
        a[i],a[j]=a[j],a[i]
        history.append((s,j))
    return s,a,history


def more(s,i,kind):
    out=[]
    for _ in range(10):
        s=next_pm(s)
        a,b=(s*C).as_integer_ratio()
        out.append((s,(a*ii.UNIT)//b,pick(s,i,kind)))
    return out


def checked(s,n,k,kind):
    result=deal(s,n,k,kind)
    assert result==ii.pop(int(s),n,k,kind)
    end,deck,trace=result
    extra=more(end,82,kind)
    assert extra==ii.more(int(end),82,kind)
    return dict(stop=end,deck=deck,draws=trace,next10=[(x,float(v/ii.UNIT).hex(),j) for x,v,j in extra])


def eyes():
    names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    m=json.loads(Path('data/derived/messages.json').read_text())['messages']
    byid=sorted(m,key=lambda t:m[t]['engine_id'])
    assert byid==names
    from_json=[m[name]['values'][0] for name in byid]
    with open('data/derived/trigrams.csv') as src:
        c0=[r for r in csv.DictReader(src) if r['index']=='0']
    assert len(c0)==9
    from_csv=[]
    for name in names:
        row,=[r for r in c0 if r['message']==name]
        a,b,c=map(int,row['digits_base5'])
        from_csv.append(25*a+5*b+c)
        assert row['type']=='up' and from_csv[-1]==int(row['value'])
        top,bot=m[name]['rows'][:2]
        assert int(str(top[0])+str(top[1])+str(bot[0]),5)==from_csv[-1]
    assert from_csv==from_json
    w=json.loads(Path('results/work/W671/deck.json').read_text())
    assert (w['p'],w['multiplier'],w['initial_state'])==(P,A,S)
    assert w['c0_by_id']==from_csv
    z,d,r=ii.pop(S,83,82,'exact')
    _,fd,fr=ii.pop(S,83,82,'floor')
    assert (z,d)==(w['state_after_shuffle'],w['deck'])
    assert w['raw_draws']==[s for s,j in r] and w['j']==[j for s,j in r]
    assert w['random_inclusive_j']==[j for s,j in fr]
    assert w['differing_draw_numbers']==[i+1 for i,(l,h) in enumerate(zip(r,fr)) if l!=h]
    assert w['inclusive_tail']==fd[74:] and w['match'] and d[74:]==from_csv
    assert ii.pop(S,83,9,'exact')[1][74:]==from_csv
    return from_csv


def fast(arg,xor):
    s=arg^xor
    d=list(range(83))
    history=[]
    for i in range(82,-1,-1):
        s=(214013*s+2531011)&0xffffffff
        v=(s>>16)&32767
        j=v%(i+1)
        d[i],d[j]=d[j],d[i]
        history.append((v,j))
    assert (d,history)==ii.fast_by_pop(arg,83,83,xor)
    more=[]
    for _ in range(10):
        s=(214013*s+2531011)&0xffffffff
        more.append((s>>16)&32767)
    assert more==[y for y,j in ii.fast_by_pop(arg,93,93,xor)[1][-10:]]
    return dict(tail=d[74:],draws=history,next10=more)


def schedules():
    return [(w,n,k) for w in [0,1] for n,k in SETUP]


def args_for(y,half,single):
    # Any truncated seed must be y. Without rounding the only extra input is p.
    # With rounding, by exponent the max half-ULP is 64 up to 2**31.
    pool={y,P}
    if single:
        for center in (y,2*y,2*y+1):
            pool.update(range(max(1,center-65),min(P,center+65)+1))
    candidates=sorted(x for x in pool if int(seed(x,half,single))==y)
    # Independent lower bounds on each monotone segment of the map.
    def lower(lo,hi,t):
        while lo<hi:
            mid=(lo+hi)//2
            if ii.normalize(mid,half,single)<t:
                lo=mid+1
            else:
                hi=mid
        return lo
    split=next((x for x in range(P-128,P+1) if half and ii.normalize(x,False,single)>=P),P+1)
    reference=[]
    for lo,hi in [(1,split),(split,P+1)]:
        reference.extend(range(lower(lo,hi,y),lower(lo,hi,y+1)))
    assert candidates==reference
    return candidates


def inverses():
    rows=[]
    offset={}
    verified=0
    for w,n,k in schedules():
        steps=w+k
        y=S*pow(A,-steps,P)%P
        v=S
        for _ in range(steps):
            v=ii.reverse(v)
        assert v==y
        offset[steps]=y
        for half,single in [(False,False),(True,False),(True,True)]:
            candidates=args_for(y,half,single)
            for x in candidates:
                for kind in RULES:
                    start=seed(x,half,single)
                    state=ii.normalize(x,half,single)
                    assert int(start)==state
                    if w:
                        start=next_pm(start)
                        state=ii.advance(state)
                    assert int(start)==state
                    setup=checked(start,n,k,kind)
                    assert setup['stop']==S
                    for stop in STOP:
                        assert checked(setup['stop'],83,stop,kind)==deals[kind][str(stop)]
                    verified+=1
                    rows.append(dict(warm=w,n=n,setup=k,half=half,floatarg=single,argument=x,
                                sampler=kind,setup_digest=digest(setup),deal_reference=kind))
    return dict(arguments=[dict(advances=h,arg=x,utc=utc(x),floatargs=args_for(x,True,True))
                           for h,x in sorted(offset.items())],rows=rows,verified=verified)


def minutes():
    note=Path('notes/gather/GATHER_2232.md').read_text().split('## Stage 3 —')[1].split('## Stage 4')[0]
    starts=[]
    for line in note.splitlines():
        if line.startswith('| 20'):
            col=line.split('|')[2]
            for match in re.finditer(r'(\d\d:\d\d) UTC',col):
                d=re.findall(r'20\d\d-\d\d-\d\d',col[:match.start()])[-1]
                starts.append(int(datetime.fromisoformat(d+'T'+match[1]).replace(tzinfo=timezone.utc).timestamp()))
    check=['2019-10-11T15:55','2020-02-24T17:54','2020-07-15T11:45','2020-10-29T15:38',
           '2020-11-24T17:58','2021-04-23T17:11','2024-08-12T19:13','2025-01-25T14:42']
    assert [utc(t) for t in starts]==[c+':00Z' for c in check]
    return starts


def clocks():
    stamps=minutes()
    tests=[base+sec for base in stamps for sec in range(60)]
    assert len(set(tests))==480
    options={
        'automatic_global_no_setup':[0],
        'manual_global_skip_last':sorted({k for n,k in SETUP if k==max(0,n-1)}),
        'global_exhaust':sorted({k for n,k in SETUP if k==n}),
        'local_warm_skip_last':sorted({1+k for n,k in SETUP if k==max(0,n-1)}),
        'local_warm_exhaust':sorted({1+k for n,k in SETUP if k==n}),
        'manual_global_both':sorted({k for n,k in SETUP}),
        'named_fresh_local':[1],
        'all':sorted({w+k for w,n,k in schedules()})}
    states={}
    hits=[]
    control_count=0
    by_input={}
    for single in (False,True):
        states[single]={h:set() for h in options['all']}
        for t in tests:
            x=int(seed(t,True,single))
            s=ii.normalize(t,True,single)
            assert x==s
            for h in range(1+max(options['all'])):
                if h in states[single]:
                    target=x*pow(A,h,P)%P
                    assert target==s
                    states[single][h].add(target)
                    if target==S:
                        hits.append([single,h,t,checked(target,83,9,'R')['deck'][74:]])
                    if t%60 in (0,59):
                        z=target
                        for _ in range(h):
                            z=ii.reverse(z)
                        assert t in args_for(z,True,single)
                        control_count+=1
                s=ii.advance(s)
        by_input[str(single)]=len({ii.normalize(t,True,single) for t in tests})
    coverage={}
    for label,offsets in options.items():
        u,v=(set.union(*(states[single][h] for h in offsets)) for single in [False,True])
        coverage[label]=dict(offsets=offsets,integer=len(u),floatarg=len(v),combined=len(u|v),
                             integer_fraction=len(u)/(P-1),combined_fraction=len(u|v)/(P-1),
                             digest_integer=digest(sorted(u)),digest_combined=digest(sorted(u|v)))
    return dict(minutes=[(t,utc(t)) for t in stamps],seconds=len(tests),starts=by_input,coverage=coverage,
                injected=control_count,hits=hits)


def boundary_seeds():
    # Include powers of two, transitions for half ULP, the halving jump and truncation.
    points={1,2,P-1,P,S}
    for b in range(24,32):
        for d in [0,1<<(b-24),1<<max(0,b-25)]:
            for delta in [-1,0,1]:
                for sign in (-1,1):
                    v=(1<<b)+sign*d+delta
                    if 1<=v<=P:
                        points.add(v)
    tests=0
    witness=[]
    for n in sorted(points):
        for half,single in [(False,False),(True,False),(True,True)]:
            s=seed(n,half,single)
            assert int(s)==ii.normalize(n,half,single)
            assert n in args_for(int(s),half,single)
            for w in range(2):
                start=next_pm(s) if w else s
                assert int(start)==(ii.advance(int(s)) if w else int(s))
                for kind in RULES:
                    for k in STOP:
                        z=checked(start,83,k,kind)
                        tests+=1
                        if n in [1,P-1,P,S] and k==83:
                            witness.append([n,half,single,w,kind,s,start,z['draws'][0],z['deck'][74:],
                                            z['stop'],digest(z)])
    return dict(arguments=len(points),cases=tests,witness=witness)


def main():
    global deals
    start=time.monotonic()
    target=eyes()
    deals={kind:{str(k):checked(S,83,k,kind) for k in STOP} for kind in RULES+['exact','floor']}
    for rule in RULES:
        assert deals[rule]['82']['deck']==deals[rule]['83']['deck']
        assert deals[rule]['9']['deck'][74:]==deals[rule]['83']['deck'][74:]
    direct={str(w):{rule:checked(next_pm(S) if w else S,83,83,rule) for rule in RULES} for w in (0,1)}
    quick={str(xor):{str(arg):fast(arg,xor) for arg in [1,S,P-1,P]} for xor in [0,12]}
    inv=inverses()
    dates=clocks()
    boundary=boundary_seeds()
    record=dict(eye=target,deals=deals,direct_argument=direct,fast=quick,inversion=inv,clock=dates,
                boundary=boundary,elapsed_s=time.monotonic()-start)
    save('replay.json',record)
    print(target)
    for w in direct:
        for rule,path in direct[w].items():
            print('argument S',w,rule,path['deck'][74:],path['stop'])
    for label, paths in deals.items():
        print(label,[v['stop'] for v in paths.values()], [j for s,j in paths['9']['draws']])
    print('inverses',inv['verified'])
    for a in inv['arguments']:
        print(a)
    for name,row in dates['coverage'].items():
        print(name,row['offsets'],row['integer'],row['floatarg'],row['combined'])
    print('hits',dates['hits'],'control',dates['injected'],'seeds',boundary['arguments'],boundary['cases'])
    print(record['elapsed_s'])


if __name__=='__main__':
    main()
