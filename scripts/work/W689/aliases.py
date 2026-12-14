"""Compare W672 E as functions, including accidental equality up to short depths."""
import ast
from collections import defaultdict
from time import perf_counter
from ports import (KS,DECK,MOD,WINDOWS,Counter,Path,alphabet,draw,it,lib,pick,
                   BASE,physical,turns,frame,states,wires,write)


def old_emit():
    path=Path('scripts/work/W672/suppress.py')
    fn=next(f for f in ast.parse(path.read_text()).body if isinstance(f,ast.FunctionDef) and f.name=='emit')
    scope={'LIMIT':1024,'Cap':RuntimeError}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),scope)
    return scope['emit']


emit=old_emit()


def old(stop,chart,mode,sign,rule):
    b=83 if rule=='retry' else 82
    d,s=DECK[stop]
    z={'raw':bytes(range(83)),'D':d,'P':bytes(map(d.index,range(83)))}[chart]
    rev=bytes(map(z.index,range(83)))
    gen=states(s,1024*20)
    cache=[]
    def u(t):
        while t>=len(cache):
            y=next(gen)
            cache.append({'round':((b-1)*y+MOD//2)//MOD,
                          'floor':b*y//MOD,'mod':y%b}[mode])
        return cache[t]
    def step(prev,cursor,x):
        j,v=emit(cursor,z[prev],x,rule,sign,u)
        return rev[v],j
    return step


def signatures():
    # c1 is the only common frame. E1 suffices for counterexamples.
    first=frame(0,1)[0]
    groups=defaultdict(list)
    for op in it.product(range(9,83),('raw','D','P'),('round','floor','mod'),
                         (1,-1),('skip','ahead','behind','retry')):
        enc=old(*op)
        sig=bytes(enc(first,0,x)[0] for x in range(30))
        groups[sig].append(op)
    return groups


def compare():
    groups=signatures()
    first=frame(0,1)[0]
    rows=[]
    for stop,size,spread in it.product([9,82],[27,30],[False,True]):
        d,z=DECK[stop]
        stream=list(states(z,20))
        bank=turns(size,spread)
        img=physical(d,first,b'',0,True,1.,stream[0])
        for space in (False,True):
            perm=[alphabet(size,False).index(c) for c in alphabet(size,space)]
            same=[op for sig,ops in groups.items()
                  if all(sig[x]==img[r] for x,r in zip(perm,bank)) for op in ops]
            tests=[]
            for op in same:
                step=old(*op)
                for (span,keep),k in it.product(WINDOWS,KS):
                    # Compare all continuations of a run of rank zero.
                    prev,cursor,h=first,0,b''
                    for t,s in enumerate(stream):
                        vals=physical(d,prev,h,span,keep,k,s)
                        diff=next((x for x,r in enumerate(bank)
                                   if vals[r]%83!=step(prev,cursor,perm[x])[0]),None)
                        if diff is not None:
                            tests.append([op,span,keep,k,t,diff,
                                          vals[bank[diff]]%83,step(prev,cursor,perm[diff])[0]])
                            break
                        prev,cursor=step(prev,cursor,perm[0])
                        h+=bytes([prev])
                    else:
                        raise AssertionError(('unresolved',op,span,keep,k))
            rows.append(dict(stop=stop,size=size,spread=spread,space_first=space,
                             first_compatible=same,counterexamples=tests))
    return rows


def uniform():
    raw,_=wires()
    rows={}
    for stop,start,size,spread in it.product([9,82],[1,3],[27,30],[False,True]):
        d,z=DECK[stop]
        c=Counter()
        for line in raw:
            for j,s in enumerate(states(z,len(line)-start),start):
                u=pick([BASE]*82,draw(s))
                assert u>=0
                floor=82*s//MOD
                c['event']+=1
                c['uniform_not_floor']+=u!=floor
                hole=d.index(line[j-1])
                a=physical(d,line[j-1],line[start:j],0,True,1.,s)
                eq=True
                for x,r in enumerate(turns(size,spread)):
                    y=(u+r-(r>hole))%82
                    v=d[y+(y>=hole)]
                    assert v==a[r]
                    old=(floor+x)%82
                    c['matched_letter']+=v==d[old+(old>=hole)]
                    c['letters']+=1
                    eq &= v==d[old+(old>=hole)]
                c['matched_event']+=eq
        rows[str((stop,start,size,spread))]=c
    return rows


def main():
    before=perf_counter()
    rows=compare()
    data=uniform()
    for r in rows:
        print(list(r.values())[:5],r['first_compatible'],Counter(x[4] for x in r['counterexamples']))
    print(data)
    write('aliases.json',dict(comparison=rows,uniform=data,seconds=perf_counter()-before))


if __name__=='__main__':
    main()
