"""Known all-pairs table reachability, with no attempt to select a key."""
from collections import Counter
import hashlib
import itertools
import json
import random
import sys
import time
import replay as r
import screen as s
from timing import DIR

def banks(use_physical):
    counts=Counter()
    seen=set()
    for source in ('window','legal'):
        with (DIR/(source+str(int(use_physical))+'.in')).open() as f:
            for _ in range(10):
                next(f)
            for meta in f:
                tag,mode,n,nr=meta.split()
                assert mode=='0' and nr=='1'
                actions=[bytes(map(int,next(f).split())) for _ in range(int(n))]
                readers=bytes(map(int,next(f).split()))
                kind=tag.split('_')[-1]
                if source=='window':
                    if kind in ('mod3','thirds','green','blue'):
                        group='rawClass'
                    elif kind in ('nearHalf','nearAll'):
                        group='rawNear'
                    else:
                        continue
                else:
                    if kind.startswith('class'):
                        group='legalClass'
                    elif kind.startswith(('swap','cycle','cut')):
                        group='legalNear'
                    else:
                        continue
                counts[group]+=1
                bank=group,bytes(sorted(readers)),tuple(sorted(set(actions)))
                if bank in seen:
                    continue
                seen.add(bank)
                yield group,tag,readers,actions
    print('nominal',counts,flush=True)

class Check:
    def __init__(self,readers,actions,restricted=False,physical=False):
        self.read=bytes(sorted(readers))
        self.q=sorted(set(actions))
        self.rows=len(self.q[0])
        self.physical=physical
        self.inv=[s.inverse(q).ljust(256,b'\0') if not physical
                  else bytes(q.index(i) for i in range(len(q))) for q in self.q]
        self.allowed={}
        for p in self.read:
            legal=[i for i,q in enumerate(self.q) if not restricted or
                   (q.index(p) not in self.read if physical else all(q[x]!=p for x in self.read))]
            self.allowed[p]=legal
        # Reach[d] is a superset for the restricted product, exact for one
        # independent queried card under the unrestricted product.
        self.reach=[frozenset(self.read)]
        for _ in range(136):
            prev=self.reach[-1]
            if len(prev)==self.rows:
                break
            if physical:
                nxt=frozenset(i for i in range(self.rows) if any(v[i] in prev for v in self.inv))
            else:
                nxt=frozenset(q[x] for q in self.q for x in prev)
            self.reach.append(nxt)
        # Later positions automatically pass once the whole deck is reachable.
        self.masks=[bytes(int(x in slots) for x in range(self.rows)) for slots in self.reach]

    def attempt(self,d,obs,limit=12,cap=100000):
        stop=min(len(obs),limit)
        accepted=set()
        seen=set()
        count=0
        # A nonempty suffix of individual constraints need not have a
        # common action. Only a failure is a certificate.
        def visit(j,state):
            nonlocal count
            if self.physical:
                pos=bytes(state.index(c) for c in obs[j:])
            else:
                pos=state
            node=(j,pos)
            if node in seen:
                return False
            if count>=cap:
                raise TimeoutError
            count+=1
            if self.physical:
                if any(x not in R for R,x in zip(self.reach,pos)):
                    return False
            else:
                for mask,x in zip(self.masks,pos):
                    if not mask[x]:
                        return False
            if j==stop-1:
                return True
            seen.add(node)
            for k in self.allowed[pos[0]]:
                if self.physical:
                    child=bytes(state[x] for x in self.q[k])
                else:
                    child=pos[1:].translate(self.inv[k])
                if visit(j+1,child):
                    return True
            return False
        state=d if self.physical else obs.translate(s.inverse(d).ljust(256,b'\0'))
        try:
            ok=visit(0,state)
            status='open' if ok else ('slot' if count==1 and not seen else 'prefix')
        except TimeoutError:
            status='cap'
        return status,count

def tiny():
    totals=Counter()
    for restricted in (False,True):
        for R in (b'\0\1',b'\1\3'):
            d=bytes([0,2,1,3])
            rows=[bytes(x) for x in ((1,2,3,0),(2,0,1,3),(3,2,0,1))]
            cp=[Check(R,rows,restricted,v) for v in (False,True)]
            # Keep only tables in which a final observation can be emitted.
            assert all(cp[0].allowed[p] for p in R)
            def prefixes(deck,left):
                if not left:
                    yield b''
                else:
                    for p in R:
                        for q in rows:
                            if restricted and p in [q[j] for j in R]:
                                continue
                            for tail in prefixes(bytes(deck[i] for i in q),left-1):
                                yield bytes([deck[p]])+tail
            possible=set(prefixes(d,4))
            for ct in itertools.product(range(4),repeat=4):
                ct=bytes(ct)
                v=cp[0].attempt(d,ct)
                assert v==cp[1].attempt(d,ct)
                assert (v[0]=='open')==(ct in possible)
                totals[v[0]]+=1
            assert cp[0].attempt(d,min(possible),cap=1)[0]=='cap'
    return totals

def generated(check,readers,actions,restricted):
    # Known-key forward physical control. In the unrestricted case deliberately
    # permute the association of readers and actions with a fixed seed.
    rng=random.Random(675)
    acts=actions.copy()
    if not restricted:
        rng.shuffle(acts)
    deck=s.D
    ct=bytearray()
    for j in range(98):
        a=rng.randrange(len(acts))
        p=readers[a]
        q=acts[a]
        ct.append(deck[p])
        if restricted:
            assert p not in [q[i] for i in readers]
        deck=bytes(deck[i] for i in q)
    return check.attempt(s.D,bytes(ct))

def main(physical):
    begin=time.perf_counter()
    toy=tiny()
    print('toy',toy,flush=True)
    data=list(map(bytes,r.inputs()[0])) if physical else s.messages()[0]
    groups={}
    digest=hashlib.sha256()
    unresolved=[]
    for group,tag,read,actions in banks(physical):
        for restricted in range(1+group.startswith('legal')):
            c=Check(read,actions,restricted,physical)
            assert all(c.allowed[x] for x in c.read)
            key=group+('_safe' if restricted else '_any')
            stats=groups.setdefault(key,Counter())
            stats['banks']+=1
            status,nodes=generated(c,read,actions,restricted)
            assert status in ('open','cap')
            stats['control_'+status]+=1
            digest.update(repr((key,tag,status,nodes)).encode())
            for dk,d in (('D',s.D),('I',s.I)):
                for f in s.FRAMES:
                    stats['settings']+=1
                    panel=[]
                    for ct in data:
                        if physical:
                            start,text=r.reset(d,f,ct)
                            start=bytes(start)
                        else:
                            start=s.frame(d,f,ct[0])
                            text=ct[int(f!='include'):]
                        status,nodes=c.attempt(start,text)
                        stats[status]+=1
                        stats['nodes']+=nodes
                        panel.append((status,nodes))
                    digest.update(repr(panel).encode())
                    if all(status in ('open','cap') for status,_ in panel):
                        stats['joint_unknown']+=1
                        unresolved.append([key,tag,dk,f])
    print(groups,len(unresolved),flush=True)
    value=dict(groups=groups,toy=toy,checks=digest.hexdigest(),joint_unknown=unresolved)
    path=DIR/('product'+str(int(physical))+'.json')
    path.write_text(json.dumps(value,indent=1)+'\n')
    print('seconds',time.perf_counter()-begin,flush=True)
    if physical:
        assert json.loads((DIR/'product0.json').read_text())==value
        s.save('product',value)

if __name__=='__main__':
    main(sys.argv[1]=='physical')
