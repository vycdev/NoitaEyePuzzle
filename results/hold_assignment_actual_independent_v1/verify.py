"""Independent frame extraction and pair-overlap bound audit.

Synthetic mode is safe before screen completion. Actual mode reads only the
pinned isolated first-eight input and completed per-hold outputs and is meant
for use after the parent reports terminal completion.
"""
import hashlib, itertools, json, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
RUNNER=ROOT/'scripts/hold_assignment_first_eight_screen.py'
MODEL=ROOT/'scripts/general_orbit_probe.py'
OPT=ROOT/'results/hold_assignment_bound_optimized_v1/optimized_calibrate.py'
BOUND=ROOT/'results/hold_assignment_bound_design_v1/bound_design.py'
SCREEN=ROOT/'results/hold_assignment_first_eight_screen_v1'
INPUT_SHA='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
N=83; TOTAL=82; HOLDS=tuple(range(83))

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def residues(ts,L): return frozenset(t%L for t in ts)
def extract(bodies,hold):
    times={}; witnesses={}; forbidden=None
    for name,seq in bodies.items():
        deck=list(range(N)); labels=[]
        for t,card in enumerate(seq):
            q=deck.index(card); labels.append(q)
            if q==hold and forbidden is None: forbidden={'message':name,'step':t}
            deck[q],deck[hold]=deck[hold],deck[q]
        witnesses[name]=labels
        if forbidden is None:
            for t,x in enumerate(labels): times.setdefault(x,set()).add(t)
    return (None if forbidden is not None else times), forbidden, witnesses

def pair_floor(xs,times,L):
    sets=[residues(times[x],L) for x in xs]
    I=sum(map(len,sets))
    if I==0:return 0
    pair_sum=0
    for i in range(len(xs)):
        for j in range(i+1,len(xs)):
            best=0
            for d in range(1,L):
                shifted={(r+d)%L for r in sets[j]}
                best=max(best,len(sets[i]&shifted))
            pair_sum+=best
    lower=(I*I+I+2*pair_sum-1)//(I+2*pair_sum)
    return max(max(map(len,sets),default=0),lower)

def pair_bound(times, designated_count=8):
    labels=tuple(sorted(times))
    n=len(labels)
    if not n:return 0,{'designated':[],'states':1,'cost_entries':0}
    des=tuple(sorted(labels,key=lambda x:(-len(times[x]),x))[:min(designated_count,n)])
    rest=tuple(x for x in labels if x not in des); k=len(des); full=(1<<k)-1
    costs={}
    for L in range(1,n+1):
        rest_sizes=sorted(len(residues(times[x],L)) for x in rest)
        for mask in range(full+1):
            chosen=[des[i] for i in range(k) if mask>>i&1]; h=len(chosen)
            if h>L or L-h>len(rest):continue
            q=L-h
            floor=pair_floor(chosen,times,L)
            quant=rest_sizes[q-1] if q else 0
            costs[L,mask]=max(floor,quant)
    inf=n+1; dp={(0,0):0}
    for covered in range(n):
        for (pos,mask),value in list(dp.items()):
            if pos!=covered:continue
            avail=full^mask; sub=avail
            while True:
                h=sub.bit_count()
                for L in range(max(1,h),n-covered+1):
                    cost=costs.get((L,sub))
                    if cost is None:continue
                    key=(covered+L,mask|sub); cand=value+cost
                    if cand<dp.get(key,inf):dp[key]=cand
                if sub==0:break
                sub=(sub-1)&avail
    if (n,full) not in dp:raise AssertionError('no pairwise relaxed partition')
    return dp[n,full],{'designated':list(des),'states':len(dp),'cost_entries':len(costs)}

def exact_small(labels,times):
    """Brute exact address assignments and cycle partitions for <=5 labels."""
    labels=tuple(labels); n=len(labels); memo={}
    def cost(mask):
        if mask in memo:return memo[mask]
        xs=[labels[i] for i in range(n) if mask>>i&1]; L=len(xs)
        best=L+1
        for tail in itertools.permutations(range(1,L),L-1):
            addr=(0,)+tail; union=set()
            for x,a in zip(xs,addr):union.update((t-a)%L for t in times[x])
            best=min(best,len(union))
        memo[mask]=best; return best
    dp={0:0}
    for mask in range(1,1<<n):
        anchor=mask&-mask; sub=mask; best=n+1
        while sub:
            if sub&anchor:best=min(best,cost(sub)+dp[mask^sub])
            sub=(sub-1)&mask
        dp[mask]=best
    return dp[(1<<n)-1]

def synthetic():
    import random
    rng=random.Random(20261005); checks=[]
    for _ in range(24):
        n=rng.randrange(2,6); labels=list(range(n)); times={}
        for x in labels:
            ts={t for t in range(8) if rng.randrange(2)}
            times[x]=ts or {rng.randrange(8)}
        got,_=pair_bound(times); exact=exact_small(labels,times)
        if got>exact:raise AssertionError(('pair bound exceeds exact optimum',times,got,exact))
        checks.append({'n':n,'pair_bound':got,'exact':exact})
    # Fixed known frame extraction, including hold contradiction location.
    bodies={'a':[3,5,2,4,1,0],'b':[2,3,1,5,4,0]}
    times,forbidden,frames=extract(bodies,0)
    if times is not None or forbidden!={'message':'a','step':5}:raise AssertionError((forbidden,frames))
    # Second test has no emitted hold in the hold-only frame.
    t2,f2,fr2=extract({'a':[1,2,3,4,5]},0)
    if f2 is not None or set(t2)!={1,2,3,4,5}:raise AssertionError((f2,t2,fr2))
    return {'status':'PASS','seed':20261005,'oracle_cases':len(checks),'cases':checks,'frame_extraction_controls':2}

def actual(lo,hi):
    started=json.loads((HERE/'STARTED.json').read_text(encoding='utf-8-sig'))
    if any(sha(ROOT/p)!=v for p,v in started['sources'].items()):raise RuntimeError('frozen source mismatch')
    blob=INPUT.read_bytes()
    if hashlib.sha256(blob).hexdigest()!=INPUT_SHA:raise RuntimeError('input SHA mismatch')
    data=json.loads(blob.decode('utf-8-sig')); rows=data['body_rows']
    bodies={name:values for name,values in rows}
    if len(bodies)!=8 or sum(map(len,bodies.values()))!=914:raise RuntimeError('body inventory mismatch')
    results=[]
    for hold in range(lo,hi+1):
        rec=json.loads((SCREEN/f'hold_{hold:02d}.json').read_text(encoding='utf-8-sig'))
        times,forbidden,frames=extract(bodies,hold)
        if forbidden:
            if rec.get('status')!='FORBIDDEN_HOLD' or rec.get('literal_certificate')!=forbidden:raise AssertionError(('forbidden mismatch',hold,forbidden,rec.get('literal_certificate')))
            results.append({'hold':hold,'status':'FORBIDDEN_HOLD','first_forbidden':forbidden});continue
        if rec.get('status')!='VALID_BOUND':raise AssertionError(('nonterminal or unexpected record',hold,rec.get('status')))
        want_times={str(x):sorted(v) for x,v in sorted(times.items())}
        if rec.get('observed_times')!=want_times:raise AssertionError(('frame T sets mismatch',hold))
        labels=set(range(N))-{hold}
        if set(times)!=labels:raise AssertionError(('all-label premise missing',hold))
        val,meta=pair_bound(times)
        block=rec.get('eight_designated_pairwise',{})
        if block.get('necessary_support_bound')!=val or block.get('selected_labels')!=meta['designated']:
            raise AssertionError(('pairwise result mismatch',hold,val,meta,block))
        old=rec['four_heavy']['necessary_support_bound']; combined=max(old,val)
        if rec.get('combined_necessary_support_bound')!=combined:raise AssertionError(('combined mismatch',hold))
        results.append({'hold':hold,'status':'PASS','pairwise':val,'old_four_heavy_receipt':old,'combined':combined,'designated':meta['designated']})
    return {'status':'PASS','range':[lo,hi],'input_sha256':INPUT_SHA,'rows':results}

if __name__=='__main__':
    if sys.flags.optimize:raise RuntimeError('optimized Python prohibited')
    if len(sys.argv)==2 and sys.argv[1]=='--synthetic':print(json.dumps(synthetic(),indent=2))
    elif len(sys.argv)==4 and sys.argv[1]=='--actual':print(json.dumps(actual(int(sys.argv[2]),int(sys.argv[3])),indent=2))
    else:raise SystemExit('usage: verify.py --synthetic | --actual LO HI (after root completion)')
