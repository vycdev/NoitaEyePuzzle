"""Driver and independent, exhaustive tiny-period verification for cycle.cpp."""
import json
import struct
import subprocess
import sys
import time
from collections import Counter
from common import P,A,N,S,BULK,OUT,save,sha
from retry_inverse import simulate,inverse,RULES,load


def parse(raw):
    lines = raw.decode().strip().splitlines()
    assert len(lines)==63
    first,count,size,x,seen = map(int,lines[0].split()[1:])
    hist = list(map(int,lines[1].split()[1:]))
    assert len(hist)==61 and sum(hist)==2*count
    stats = [list(map(int,line.split())) for line in lines[2:-1]]
    assert len(stats)==60 and all(len(s)==12 for s in stats)
    assert sum(i*w for i,w in enumerate(hist))==sum(s[4] for s in stats)
    return dict(first=first,count=count,menu_size=size,last=x,seen=seen,hist=hist,
                stats=stats,seconds=float(lines[-1].split()[1]))


def tiny():
    checks = 0
    for p,a in [(31,3),(43,3)]:
        menu = [v for v in range(1,p) if v%4 in (0,1)]
        args = [str(BULK/'cycle'),str(p),str(a),'5','0',str((p-1)//2)]
        counts = parse(subprocess.check_output(args,input=struct.pack(f'<{len(menu)}I',*menu)))
        assert counts['seen']==1 and counts['menu_size']==len(menu)
        support = Counter({x:0 for x in range(1,p)})
        for row in counts['stats']:
            n,r,f,k = row[:4]
            sample = [simulate(seed,n,r,f,k,p,a) for seed in range(1,p)]
            ends = Counter(t for t,d in sample)
            support.update(ends.keys())
            assert row[4:10]==[len(ends),p-1,sum(ends[v] for v in menu),
                               len(set(menu)&ends.keys()),ends[5],max(ends.values())]
            assert ends[row[10]]==row[9] and row[11]==max(d for t,d in sample)
            checks += len(sample)
        assert Counter(support.values())==Counter(dict(enumerate(counts['hist'])))
    print('small exhaustive checks',checks,flush=True)
    return checks


def part(j):
    path = BULK/'targets.u32'
    info = load('union')
    assert sha(path.read_bytes())==info['sha256']
    assert N==2*3**2*7*11*31*151*331
    assert all(pow(A,N//q,P)!=1 for q in (2,3,7,11,31,151,331))
    # Disjoint halves of [1,N/2] in forward draw index, with complements.
    start,end = [0,N//4,N//2][j:j+2]
    args = [str(BULK/'cycle'),str(P),str(A),str(S),str(start),str(end-start)]
    with path.open('rb') as f:
        row = parse(subprocess.check_output(args,stdin=f))
    assert row['menu_size']==info['stages']['retry']['count']
    assert row['last']==pow(A,end,P)
    save('cycle'+str(j)+'.json',row)
    print(j,row['seconds'],row['seen'],flush=True)


def combine():
    t0 = time.perf_counter()
    a,b = [load('cycle'+str(j)) for j in range(2)]
    retry = load('retry')
    assert a['first']==0 and a['count']==b['first'] and b['first']+b['count']==N//2
    assert a['seen']+b['seen']==1
    hist = [x+y for x,y in zip(a['hist'],b['hist'])]
    assert sum(hist)==N
    totals = []
    for i,rule in enumerate(RULES):
        v,w = a['stats'][i],b['stats'][i]
        assert list(rule)==v[:4]==w[:4]==retry['per_setup'][i]['rule']
        support,mass,hits,matched,at_s = [v[j]+w[j] for j in range(4,9)]
        assert mass==N and retry['per_setup'][i]['preimage_count']==at_s
        assert retry['per_setup'][i]['distinct']<=matched<=hits
        peak,x = max(v[9:11],w[9:11])
        # Every peak and its two extreme starting seeds are checked independently.
        lo,hi = inverse(x,*rule)
        assert peak==hi-lo+1
        for d in (lo,hi):
            assert simulate(x*pow(A,-d,P)%P,*rule)==(x,d)
        totals.append(dict(rule=rule,support=support,possible_fraction=support/N,
                           preimages_S=at_s,matched_endpoints=matched,weighted_hits=hits,
                           weighted_fraction=hits/N,max_multiplicity=peak,
                           peak_endpoint=x,max_draws=max(v[-1],w[-1])))
    summary = dict(union_support=N-hist[0],hist=hist,profiles=totals,
                   seconds=[a['seconds'],b['seconds']],postcheck_s=time.perf_counter()-t0)
    save('conditional.json',summary)
    print('union',N-hist[0],'fraction',1-hist[0]/N)
    for k in ('support','weighted_hits','max_multiplicity','max_draws'):
        print(k,min(t[k] for t in totals),max(t[k] for t in totals))


if __name__ == '__main__':
    action = sys.argv[1]
    if action=='tiny':
        tiny()
    elif action=='combine':
        combine()
    else:
        part(int(action))
