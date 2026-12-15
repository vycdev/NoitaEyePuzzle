"""Exact profile completion by Hall conditions, separate for each selector bit."""
from collections import Counter
import itertools
from random import Random
import time

from common import EXES, frames, run, verify, write, cpu
from grouping import group
from practice import planted, english, books_for
from repeated import impose
from terminal import cases


class Half:
    def __init__(self,ranks):
        # Each rank can go to one of 9 profiles. For each tag find how
        # many ranks are confined to S for every subset S of profiles.
        self.ranks=ranks
        need=[[0]*512 for _ in range(3)]
        for t,mask in ranks.values():
            assert 0<mask<512
            need[t][mask]+=1
        for counts in need:
            for i in range(9):
                b=1<<i
                for m in range(512):
                    if m&b:
                        counts[m]+=counts[m^b]
        self.need=need
        self.base=list(map(max,zip(*need)))
        # Retain tightest lower bound on each subset. If the bound ties
        # between tags, no single extra copy can lower it.
        self.owners=[]
        for i,b in enumerate(self.base):
            winner=[j for j in range(3) if need[j][i]==b]
            self.owners.append(winner[0] if len(winner)==1 else -1)

    def allocate(self,budget,spare,deadline):
        req=self.base
        if spare is not None:
            i,t=spare
            req=[v-int(m>>i&1 and self.owners[m]==t) for m,v in enumerate(req)]
        floor=[req[1<<i] for i in range(9)]
        if spare is not None:
            floor[spare[0]]=max(floor[spare[0]],1)
        if sum(floor)>budget:
            return None
        # Account for the compulsory slots on both sides of each cut.
        weights=[0]*512
        cuts=[]
        for m in range(1,512):
            bit=m&-m
            weights[m]=weights[m^bit]+floor[bit.bit_length()-1]
            if req[m]>weights[m]:
                if req[m]+sum(floor)-weights[m]>budget or req[m]+req[511^m]>budget:
                    return None
                subset=tuple(i for i in range(9) if m>>i&1)
                cuts.append((len(subset),subset,req[m]))
        cuts.sort()
        tried=set()

        def place(cap):
            if cap in tried:
                return None
            if len(tried)%128==0 and time.process_time()>deadline:
                raise TimeoutError
            tried.add(cap)
            total=sum(cap)
            for _,subset,minimum in cuts:
                deficit=minimum-sum(cap[i] for i in subset)
                if deficit>0:
                    if total+deficit>budget:
                        return None
                    # Every extension must increase at least one such profile.
                    for i in subset:
                        child=cap[:i]+(cap[i]+1,)+cap[i+1:]
                        solution=place(child)
                        if solution:
                            return solution
                    return None
            return cap
        return place(tuple(floor))

    def minimum(self,k,deadline):
        for size in range(self.base[-1],k+1):
            answer=self.allocate(size,None,deadline)
            if answer is not None:
                return answer
        return None

    def save_one(self,k,deadline):
        for p,t in itertools.product(range(9),range(3)):
            cap=self.allocate(k,(p,t),deadline)
            if cap is not None:
                return cap,(p,t)
        return None

    def assign(self,cap,spare,b,selected):
        for t in range(3):
            places=[p for p in range(9) for _ in range(cap[p]+(spare==(p,t)))]
            slot={}
            def augment(r,used):
                for i,p in enumerate(places):
                    if i not in used and self.ranks[r][1]>>p&1:
                        used.add(i)
                        if i not in slot or augment(slot[i],used):
                            slot[i]=r
                            return True
                return False
            for r,(tag,_) in self.ranks.items():
                if tag==t:
                    assert augment(r,set())
            for i,r in slot.items():
                p=places[i]
                selected[r]=((b,p//3,p%3),t)


def balance(known,n,deadline):
    k=(n-1)//3
    halves=[]
    for b in (0,1):
        ranks={}
        for r,((bit,x,y),t) in known.items():
            if b==bit:
                mask=sum(1<<p for p in range(9) if x in (None,p//3) and y in (None,p%3))
                ranks[r]=t,mask
        halves.append(Half(ranks))
    # With one duplicate, replacing that copy with a complete triple
    # increases the cost by at most one. Only the k+1 case needs testing.
    caps=[]
    for half in halves:
        cap=half.minimum(k+1-sum(map(sum,caps)),deadline)
        if cap is None:
            return None
        caps.append(cap)
    spare=[None,None]
    if sum(map(sum,caps))==k+1:
        for i,h in enumerate(halves):
            result=h.save_one(sum(caps[i])-1,deadline)
            if result:
                caps[i],spare[i]=result
                break
        else:
            return None
    selected={}
    for i,h in enumerate(halves):
        h.assign(caps[i],spare[i],i,selected)
    answer=group(selected,n)
    assert answer and len(selected)==len(known)
    return answer


def solve(ev,d,selector,n,deadline):
    forms=[{i:1} for i in range(165)]
    forms[ev[0][1]]={}
    forms[-1]={}
    refs={}
    for t,a,s,o,h in ev:
        key=selector[s],o
        row=a,h,d[t]
        if key in refs:
            assert impose(forms,row,refs[key])
        else:
            refs[key]=row
    cols=list(selector)+list(range(n,2*n+1))
    keys=sorted(set().union(*(forms[r].keys() for r in cols))-{-1})
    count=0
    for digits in itertools.product(range(3),repeat=len(keys)):
        if time.process_time()>deadline:
            raise TimeoutError
        point=dict(zip(keys,digits))
        point[-1]=1
        val={r:sum(point[j]*v for j,v in forms[r].items())%3 for r in cols}
        p={r:[selector[r],None,None] for r in selector}
        for (b,o),(a,h,digit) in refs.items():
            p[o][b+1]=(val[a]-val[h+82]-digit)%3
        count+=1
        res=balance({r:(p[r],val[r]) for r in selector},n,deadline)
        if res:
            return res,len(keys),count
    return None,len(keys),count


def tiny():
    rng=Random(79211)
    tests=Counter()
    for n in (4,7):
        groups=books_for(n)
        for i in range(240):
            names,tags=rng.choice(groups)
            known={}
            prof=[(rng.randrange(2),rng.randrange(3),rng.randrange(3)) for _ in range((n-1)//3)]
            for r in range(n):
                if rng.randrange(7):
                    l,x,y=prof[names[r]]
                    if i%2:
                        l,x,y=rng.randrange(2),rng.randrange(3),rng.randrange(3)
                    known[r]=((l,x if rng.randrange(2) else None,y if rng.randrange(2) else None),
                              tags[r] if i%3 else rng.randrange(3))
            def valid(grouping):
                h={}
                for r,(p,t) in known.items():
                    if grouping[1][r]!=t:
                        return False
                    for j,v in enumerate(p):
                        if v is not None and h.setdefault((grouping[0][r],j),v)!=v:
                            return False
                return True
            truth=any(map(valid,groups))
            res=balance(known,n,time.process_time()+2)
            assert truth==bool(res) and (not res or valid(res))
            tests['feasible' if truth else 'empty']+=1
    return tests


if __name__=='__main__':
    tests=tiny()
    print(tests,flush=True)
    start=cpu()
    info,packet,ev,d,book=planted(7,english(),frames.decks())
    row,variant,alt,seq=next(t for t in cases(*packet,ev,book,d) if t[0]['panel']==0 and t[0]['sign']==-1)
    evaluations=[]
    def checked(*args):
        result=solve(*args)
        if result[0]:
            def recover(events,assignment):
                labels,tags,profile=assignment
                table={}
                for t,a,s,o,h in events:
                    bit=profile[labels[s]][0]
                    digit=(tags[a]-d[t]-profile[labels[o]][1+bit])%3
                    assert table.setdefault(h,digit)==digit
                assert len(table)==83
                return table
            planted_g=recover(ev,book)
            found=recover(alt,result[0])
            shift=(found[82]-planted_g[82])%3
            equal=all((found[i]-planted_g[i])%3==shift for i in found)
            if equal:
                labels,tags,profile=result[0]
                normalized=labels,[(t-shift)%3 for t in tags],profile
                verify(normalized,alt,d,variant,planted_g)
            evaluations.append(equal)
        return result
    results=[run(exe,alt,d,82,seq,34,variant,complete=checked,leaf_fraction=0.88) for exe in EXES]
    a,b=results
    if all(r['status'] in ('FEASIBLE','EMPTY') for r in results):
        for k in ('status','nodes','paths','leaves','closed','covered','depth','group_nodes','max_dim'):
            assert a[k]==b[k]
    print(results)
    write('hall.json',dict(tiny=tests,cpu=cpu()-start,seed=info['seed'],panel=0,sign=-1,walks=results,normalized_G_replayed=evaluations))
