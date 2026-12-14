"""Small numbers of unrelated spelling tapes. Never retain a grouping."""
import sys
import itertools
from random import Random
from common import *
import eyes
import controls


def assignments(n,k):
    def rec(prefix,m):
        if len(prefix)==n:
            if m==k:
                yield prefix
            return
        for val in range(min(m+1,k)):
            yield from rec(prefix+(val,),max(m,val+1))
    out=list(rec((),0))
    alt=set()
    for seq in itertools.product(range(k),repeat=n):
        order=list(dict.fromkeys(seq))
        if len(order)==k:
            alt.add(tuple(order.index(i) for i in seq))
    assert out==sorted(alt)
    return out


def evaluate(cases,mode,limit=890):
    payload=f'{len(cases)} {limit}\n'
    for packet,tests,control in cases:
        payload+=f'{len(packet)} {len(tests)} {control} '+pack(packet)+'\n'
        payload+=''.join(str(a)+' '+' '.join(map(str,ids))+'\n' for a,ids in tests)
    before=time.monotonic()
    *lines,cpu=command('groups',[mode],payload).splitlines()
    out=[list(map(int,r.split())) for r in lines]
    assert len(out)==len(cases) and all(len(row)==len(cases[j][1]) for j,row in enumerate(out))
    return out,float(cpu),time.monotonic()-before


def exact(packet,ids,a):
    # Enumerate all finishing orders on tiny graphs.
    times={y:set() for row in packet for y in row}
    for i,row in zip(ids,packet):
        for t,y in enumerate(row):
            times[y].add((i,t))
    peers={x:{y for y in times if times[x]&times[y]} for x in times}
    for order in itertools.permutations(peers):
        border=set()
        seen=set()
        for x in order:
            seen.add(x)
            border=(border|peers[x])-seen
            if len(border)>=a:
                break
        else:
            return True
    return False


def checks():
    rng=Random(732)
    before=time.monotonic()
    tiny=[]
    for i in range(100):
        p=[[rng.randrange(6) for _ in range(6)] for _ in range(5)]
        tiny.append((p,[(1+i%4,s) for k in (2,3) for s in assignments(5,k)],1))
    z=evaluate(tiny,'primary')[0]
    assert z==evaluate(tiny,'verify')[0]
    for (p,tests,_),row in zip(tiny,z):
        for (a,ids),v in zip(tests,row):
            assert (v==0)==exact(p,ids,a)
    planted=[]
    witnesses=[]
    prefixes=0
    for letters,body in controls.books():
        for b,rule in RULES:
            base=w.decks()[b]
            begin=w.start_of(*rule)
            for k in (2,3):
                pattern=rng.choice(assignments(9,k))
                deck=list(range(82))
                rng.shuffle(deck)
                pools={c:[deck.pop()] for c in letters}
                for r in deck:
                    pools[rng.choice(letters[:-1])].append(r)
                tapes=[tape(pow(G,rng.randrange(P-1),P),max(LENS)) for _ in range(k)]
                packet=[]
                wires=[]
                for i,n in enumerate(LENS):
                    off=rng.randrange(len(body)-n)
                    vals=[pools[c][ordinal(tapes[pattern[i]][t],len(pools[c]),k%2)]
                          for t,c in enumerate(body[off:off+n+1-begin])]
                    packet.append(vals)
                    enc,arg=(w.enc_sd,begin) if rule[0]=='SD' else (w.enc_machine,rule[1])
                    wires.append(enc(base,vals,arg,[base[74+i],66,5][:begin]))
                replay(base,rule,packet,wires)
                planted.append((packet,[(len(letters),pattern)],2))
                points={}
                same={}
                for j,line in enumerate(packet):
                    for t,v in enumerate(line):
                        points.setdefault(v,set()).add(tapes[pattern[j]][t])
                        same.setdefault(v,set()).add((pattern[j],t))
                finish=sorted(points,key=lambda v:(max(points[v]),v))
                done=set()
                sequence=list(pattern)
                for v in finish:
                    done.update(same[v])
                    active=sum(bool(done & same[u]) for u in finish[finish.index(v)+1:])
                    assert active<len(letters)
                    prefixes+=1
                    sequence.extend([v,active])
                witnesses.append((packet,[(len(letters),sequence)],3))
    x=evaluate(planted,'primary')[0]
    assert x==evaluate(planted,'verify')[0]
    assert all(r[0] in (0,-1) for r in x)
    for mode in ('primary','verify'):
        assert evaluate(witnesses,mode)[0]==[[0]]*len(planted)
    receipt=dict(witnesses=len(planted),prefixes=prefixes,tiny=sum(map(len,z)),reachable=sum(r.count(0) for r in z),plants=len(x),
                 positive_caps=sum(r[0]==-1 for r in x),wall=time.monotonic()-before)
    print(receipt)
    save('groups_controls.json',receipt)


def real(mode):
    assert json.loads((OUT/'groups_controls.json').read_text())['plants']==48
    _,_,packets=eyes.inputs()
    used=0
    before=time.monotonic()
    tests={}
    for k in (2,3):
        patterns=assignments(9,k)
        # Bound the hard 37-pool arm separately, retaining time for lower widths.
        unresolved={tag:patterns for tag in packets}
        for a,budget in [(37,700),(30,805),(27,880)]:
            if not any(unresolved.values()):
                continue
            cases=[(p,[(a,v) for v in unresolved[t]],0) for t,p in packets.items()]
            z,cpu,_=evaluate(cases,mode,max(0,budget-used))
            used+=cpu
            for t,row in zip(packets,z):
                tests[f'{k}/{a}/{t}']=dict(checked=len(row),proved=sum(x>0 for x in row),
                     capped=row.count(-1),skipped=row.count(-2),open=row.count(0),
                     chain=sum(x>=1000 for x in row),large=sum(100<=x<1000 for x in row))
                unresolved[t]=[s for s,x in zip(unresolved[t],row) if x<=0]
            print(k,a,used,sum(map(len,unresolved.values())),flush=True)
    assert used<900
    save('groups_'+mode+'.json',dict(cpu=used,wall=time.monotonic()-before,tests=tests))


def compare():
    x,y=[json.loads((OUT/('groups_'+m+'.json')).read_text()) for m in ['primary','verify']]
    print(x['cpu'],y['cpu'])
    assert x['tests']==y['tests']
    for k in (2,3):
        for a in (37,30,27):
            c=Counter()
            for tag,v in x['tests'].items():
                if tag.startswith(f'{k}/{a}/'):
                    c.update(v)
            print(k,a,c)


if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='controls':
        checks()
    elif mode=='compare':
        compare()
    else:
        real(mode)
