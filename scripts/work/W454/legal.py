"""Exact conditional score laws for legal held-panel replacements."""
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product, permutations
from time import perf_counter
from screen import E, DATA, LABEL, ORDER, OUT, SPLITS, PROBES, common, read
from replay import reconstruct
from blocks import indicator


def choices(cells,h):
    result={}
    for p,x in cells.items():
        a={x[i] for i in range(9) if i!=h and i%2==h%2}
        b={x[i] for i in range(9) if i%2!=h%2}
        if a.isdisjoint(b):
            result[p]=[int(v in a)-int(v in b) for v in range(5)]
    return result


def law(msg,options):
    states=Counter({(-1,0,0):1})
    for t in msg['trigrams']:
        pos=list(map(tuple,t['coordinates']))
        new=Counter()
        for v in range(83):
            digits=[v//25,v//5%5,v%5]
            if any(d!=orig and p not in options for d,orig,p in zip(digits,t['digits'],pos)):
                continue
            gain=sum(options[p][d] for p,d in zip(pos,digits) if p in options)
            hits=sum(options[p][d]==1 for p,d in zip(pos,digits) if p in PROBES)
            for (prev,s,h),count in states.items():
                if prev!=v:
                    new[v,s+gain,h+hits]+=count
        states=new
    dist=Counter()
    for (_,s,h),count in states.items():
        dist[s,h]+=count
    return dist


def independent(name,board,options):
    # Rebuild coordinates from CSV, then replace digits as weighted deltas.
    with (DATA/'trigrams.csv').open() as f:
        rows=[row for row in csv.DictReader(f) if row['message']==name]
    address={}
    orig=[]
    offsets=Counter()
    for index,row in enumerate(rows):
        r=2*int(row['row_pair'])
        c=3*(offsets[r]//2)
        offsets[r]+=1
        loc=[(r,c),(r,c+1),(r+1,c)] if row['type']=='up' else [(r+1,c+2),(r+1,c+1),(r,c+2)]
        for p,w in zip(loc,[25,5,1]):
            address[p]=(index,w)
        orig.append(int(row['value']))
    assert all(0<=v<=82 for v in orig) and all(a!=b for a,b in zip(orig,orig[1:]))
    runs=[]
    for p in sorted(options,key=address.get):
        if not runs or address[p][0]>address[runs[-1][-1]][0]+1:
            runs.append([])
        runs[-1].append(p)
    def legal(sites,digits):
        changes=Counter()
        for p,v in zip(sites,digits):
            i,w=address[p]
            changes[i]+=(v-board[p])*w
        for i in changes:
            n=orig[i]+changes[i]
            if n>82 or n<0 or any(0<=j<len(orig) and n==orig[j]+changes[j] for j in (i-1,i+1)):
                return False
        return True
    dist=Counter({(0,0):1})
    for run in runs:
        part=Counter()
        for digits in product(range(5),repeat=len(run)):
            if legal(run,digits):
                calls={p:options[p][v] for p,v in zip(run,digits)}
                part[sum(calls.values()),sum(calls.get(p)==1 for p in PROBES)]+=1
        combined=Counter()
        for (s,h),n in dist.items():
            for (u,k),m in part.items():
                combined[s+u,h+k]+=m*n
        dist=combined
    return dist,address,legal


def e5(cells,options,address,legal,dist):
    sites=list(options)
    assert len(sites)==6
    board={p:x[8] for p,x in cells.items()}
    wgroups=[[p for p in sites if address[p][1]==w] for w in (25,5,1)]
    variants=[set(permutations(board[p] for p in group)) for group in wgroups]
    allowed=set()
    for triple in product(*variants):
        sub={p:v for group,values in zip(wgroups,triple) for p,v in zip(group,values)}
        allowed.add(tuple(sub[p] for p in sites))
    base=[sum(sum(indicator(x,s)[0]) for p,x in cells.items() if p not in options) for s in SPLITS]
    vectors={(p,d):[sum(indicator(cells[p][:8]+(d,),s)[0]) for s in SPLITS]
             for p in sites for d in range(5)}
    exact=Counter()
    perm=Counter()
    ranks=Counter()
    both=Counter()
    for digits in product(range(5),repeat=6):
        if not legal(sites,digits):
            continue
        scores=[options[p][v] for p,v in zip(sites,digits)]
        hit=sum(score==1 for p,score in zip(sites,scores) if p in PROBES)
        exact[sum(scores),hit]+=1
        if digits in allowed:
            perm[sum(scores),hit]+=1
        totals=[sum(t) for t in zip(base,*(vectors[p,v] for p,v in zip(sites,digits)))]
        rank=sum(t>=totals[SPLITS.index(E)] for t in totals)
        ranks[rank]+=1
        if hit==2:
            both[rank]+=1
        if digits==tuple(board[p] for p in sites):
            assert rank==99
    assert exact==dist
    return dict(sites=sites,weights=[address[p][1] for p in sites],ranks=dict(sorted(ranks.items())),
                ranks_both=dict(sorted(both.items())),permutations=len(allowed),
                legal_permutations=sum(perm.values()),perm_tail=str(Fraction(sum(v for (s,h),v in perm.items() if s>=-2),sum(perm.values()))),
                perm_dist={str(k):v for k,v in sorted(perm.items())})


if __name__=='__main__':
    start=perf_counter()
    cells=common(read())
    raw=json.loads((DATA/'messages.json').read_text())['messages']
    boards=reconstruct()
    results={}
    pvalues={}
    for h,name in enumerate(ORDER):
        options=choices(cells,h)
        obs=sum(calls[boards[h][p]] for p,calls in options.items())
        dist=law(raw[name],options)
        check,address,legal=independent(name,boards[h],options)
        assert dist==check and dist[obs,sum(options[p][boards[h][p]]==1 for p in PROBES)]>0
        n=sum(dist.values())
        pval=Fraction(sum(v for (s,k),v in dist.items() if s>=obs),n)
        pvalues[name]=pval
        result=dict(sites=len(options),obs=obs,legal=n,low=min(dist)[0],high=max(dist)[0],
                    both=sum(v for (s,k),v in dist.items() if k==2),tail=str(pval))
        print(name,result,flush=True)
        result['distribution']={str(k):v for k,v in sorted(dist.items())}
        results[name]=result
        if name=='east5':
            result['check']=e5(cells,options,address,legal,dist)
            print(result['check'])
    adj=Fraction(0)
    for i,name in enumerate(sorted(pvalues,key=pvalues.get)):
        adj=min(1,max(adj,pvalues[name]*(9-i)))
        results[name]['holm']=str(adj)
    results['elapsed']=perf_counter()-start
    print(results['elapsed'])
    (OUT/'legal.json').write_text(json.dumps(results,indent=2)+'\n')
