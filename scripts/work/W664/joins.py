"""Minimum interrupted joins, with a second route through the singleton gaps."""
from itertools import combinations
from collections import Counter
import json
from time import monotonic
from subprocess import check_output
from lattice import TMP
from weave import OUT, TEXT, WORDS, panels, separate, tokens, check_hit, pattern
from routes import bitpath


def interruptions(z):
    return sum(y>x+1 for x,y in zip(z,z[1:]))


def allocate(v,fixed,lower,cap,direct):
    # All repeated positions fixed, every remaining symbol a singleton.
    points=[j for j,x in enumerate(fixed) if x]
    assert points[0]<=1 and points[-1]==30
    groups=[]
    blocked={v[j] for j in fixed if j}
    for a,b in zip([-1]+points,points):
        n=b-a-1
        if not n:
            continue
        left=0 if a<0 else fixed[a]
        end=fixed[b]
        base=int(a>=0 and end-left-1>n)
        choices=[]
        if direct:
            cand=combinations(range(left+1,end),n)
        else:
            # Allocate the excess as positive jumps at chosen joins.
            def options():
                excess=end-left-1-n
                for jumps in range(min(n+1,excess,base+cap-lower+(a<0))+1):
                    for where in combinations(range(n+1),jumps):
                        if not jumps and excess:
                            continue
                        for cuts in combinations(range(1,excess),max(0,jumps-1)):
                            parts=(0,*cuts,excess)
                            delta=dict(zip(where,(y-x for x,y in zip(parts,parts[1:]))))
                            yield tuple(left+1+i+sum(x for k,x in delta.items() if k<=i) for i in range(n))
            cand=options()
        for seq in cand:
            cost=interruptions((() if a<0 else (left,))+tuple(seq)+(end,))-base
            if cost>cap-lower:
                continue
            names={v[i] for i in seq}
            if len(names)==n and not names&blocked:
                choices.append((cost,seq,names))
        if not choices:
            return None
        groups.append((a,b,choices))
    groups.sort(key=lambda g:len(g[2]),reverse=not direct)
    answer=list(fixed)
    def visit(j,left,taken):
        if j==len(groups):
            return True
        a,b,opts=groups[j]
        for cost,seq,names in opts:
            if cost<=left and not names&taken:
                answer[a+1:b]=seq
                if visit(j+1,left-cost,taken|names):
                    return True
        return False
    if visit(0,cap-lower,set()):
        assert interruptions(answer)<=cap
        return answer


def suffix(path):
    stream=list(map(iter,TEXT))
    t=tokens([(l,next(stream[l])) for l in path],False)
    stop=min(max(i for i,l in enumerate(path) if l==k) for k in (0,1))+1
    selected=[i for i in range(stop,31) if any(path[i]!=path[j] and t[i]==t[j] for j in range(i))]
    new=[i for i in selected if not any(path[i]==path[j] and t[i]==t[j] for j in range(i))]
    a,b=separate(t,path)
    live,ended=(a,b) if path[-1]==0 else (b,a)
    tail=len(live)-(31-stop)
    common=[j for j in range(tail,len(live)) if live[j] in set(ended)]
    exclusive=[j for j in common if live.index(live[j])==j]
    assert [i-stop+tail for i in selected]==common and [i-stop+tail for i in new]==exclusive
    return t, (31-stop,len(selected),len(new))


def solve(v,rows,ref):
    jobs=[(f,sol) for f,g in rows for sol in g]
    data=' '.join(map(str,(''.join(TEXT),len(v)-1,len(jobs),*v[1:])))+'\n'
    data+=''.join(' '.join(map(str,(f,*sol)))+'\n' for f,sol in jobs)
    lines=check_output([str(TMP/'clocks'),'emit'],input=data,text=True).splitlines()
    assert len(lines)==ref['pairs']
    costs=[]
    paths=set()
    for line in lines:
        raw=tuple(map(int,line.split()))
        paths.add(raw[0])
        costs.append((raw[1],raw[0],raw[2:]))
    assert len(paths)==ref['schedules']
    costs.sort()
    suffixes=Counter()
    for mask in paths:
        t,stats=suffix(bitpath(mask,31))
        suffixes[stats]+=1
    audits=[]
    for cap in range(costs[0][0],31):
        trials=0
        for lower,mask,fix in costs:
            if lower>cap:
                break
            trials+=1
            by_index=allocate(v,fix,lower,cap,True)
            by_jump=allocate(v,fix,lower,cap,False)
            assert bool(by_index)==bool(by_jump)
            if by_index:
                path=bitpath(mask,31)
                t,stats=suffix(path)
                for pos in (by_index,by_jump):
                    assert interruptions(pos)==cap and pos==sorted(set(pos))
                    check_hit(tuple(v[i] for i in pos),t,path,WORDS)
                audits.append((cap,trials))
                return dict(minimum=cap,path=''.join(map(str,path)),positions=by_index,
                            audit=audits,suffixes=[[*k,num] for k,num in sorted(suffixes.items())],
                            cross=Counter({k:sum(z for (n,c,e),z in suffixes.items() if c==k)
                                           for k in {c for n,c,e in suffixes}}),
                            exclusive=Counter({k:sum(z for (n,c,e),z in suffixes.items() if e==k)
                                               for k in {e for n,c,e in suffixes}}))
        audits.append((cap,trials))
    raise AssertionError


if __name__=='__main__':
    start=monotonic()
    out={}
    ref=json.loads((OUT/'clocks.json').read_text())
    for n,v in panels().items():
        rows=json.loads((TMP/(n+'.json')).read_text())
        if rows:
            ans=solve(v,rows,ref[n])
            out[n]=ans
            print(n,{k:v for k,v in ans.items() if k!='suffixes'},monotonic()-start,flush=True)
    out['seconds']=monotonic()-start
    (OUT/'joins.json').write_text(json.dumps(out,indent=2)+'\n')
