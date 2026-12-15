"""A second uniqueness proof on practice cases. No H columns or binary planes."""
from collections import Counter, defaultdict
import time

from common import frames, write
from practice import planted, english


def update(expr, factor, other):
    for col, value in other.items():
        new = (expr.get(col,0)+factor*value)%3
        if new:
            expr[col] = new
        else:
            expr.pop(col,None)


def difference(forms, first, second):
    # Residual = T[a] - G[g] - d[t]. Subtract the second from the first.
    a,g,k = first
    b,h,l = second
    row = forms[a].copy()
    update(row,-1,forms[g+82])
    update(row,-1,forms[b])
    update(row,1,forms[h+82])
    update(row,l-k,{-1:1})
    return row


def impose(forms, first, second):
    """Substitute one pivot everywhere. Never modify a shared expression."""
    row=difference(forms,first,second)
    if not row:
        return True
    col=min((v for v in row if v>=0),default=None)
    if col is None:   # a nonzero constant would have to vanish
        return False
    coef=row.pop(col)
    assert forms[col]=={col:1}
    for i,expr in enumerate(forms):
        if col in expr:
            changed=expr.copy()
            factor=changed.pop(col)
            update(changed,-factor*coef,row)  # 1 and 2 are self-inverse
            forms[i]=changed
    assert not difference(forms,first,second)
    return True


def prove(ev, d, book):
    start=time.process_time()
    counts=Counter()
    target={}
    refs=defaultdict(dict)
    forms=[{i:1} for i in range(165)]
    forms[ev[0][1]]={}
    forms[-1]={}  # G[82]
    names,tags,profiles=book
    for t,a,s,o,g in ev:
        b=profiles[names[s]][0]
        v=(tags[a]-d[t]-profiles[names[o]][1+b])%3
        assert target.setdefault(g,v)==v
        event=(a,g,d[t])
        if o in refs[s]:
            assert impose(forms,event,refs[s][o])
        else:
            refs[s][o]=event
    goal=[(target[g]-target[82])%3 for g in range(82)]
    assert len(target)==83

    def fixed(f):
        return sum(not expr or set(expr)=={-1} for expr in f[82:-1])

    initial=fixed(forms)
    assert all(any(i>=0 for i in e) or e.get(-1,0)==v for e,v in zip(forms[82:],goal))
    order=sorted(refs,key=lambda s:(-len(refs[s]),s))
    counts['repeats']=len(ev)-sum(map(len,refs.values()))

    def choose(s,b,f,history):
        new=f[:]
        other=[history[0],history[1]]
        obj=history[b].copy()
        other[b]=obj
        for o,row in refs[s].items():
            if o in obj:
                if not impose(new,row,obj[o]):
                    return None
            else:
                obj[o]=row
        return new,other

    def walk(f,history,left,depth):
        counts['states']+=1
        counts['depth']=max(counts['depth'],depth)
        if time.process_time()-start>10:
            raise TimeoutError
        if fixed(f)==82 and [e.get(-1,0) for e in f[82:-1]]==goal:
            counts['forced']+=1
            return True
        if not left:
            counts['open']+=1
            return False
        # Both outcomes are checked for every branched selector, including
        # a forced one. Prefer immediate contradiction, then G determination.
        best=None
        for s in left:
            children=[choose(s,b,f,history) for b in (0,1)]
            values=[fixed(c[0]) if c else 83 for c in children]
            score=(max(values)==83,min(values),max(values),len(refs[s]))
            if best is None or score>best[0]:
                best=score,s,children
            if max(values)==83:
                break
        _,s,children=best
        future=[v for v in left if v!=s]
        for c in children:
            if c is None:
                counts['empty']+=1
            elif not walk(*c,future,depth+1):
                return False
        return True

    # Globally exchange the two unnamed tables to give order[0] bit zero.
    try:
        done=walk(forms,[refs[order[0]],{}],order[1:],1)
    except TimeoutError:
        done=False
        counts['timeout']=1
    if done:
        assert counts['forced']>0
        # Each internal state has two children. Contradictions never recurse.
        assert counts['empty']+counts['forced']==counts['states']-counts['forced']+1
    return dict(status='FORCED' if done else 'UNKNOWN',initial=initial,
                cpu=time.process_time()-start,**counts)


def main():
    start=time.process_time()
    bases,books=frames.decks(),english()
    cases=[]
    for i in range(36):
        info,_,ev,d,book=planted(i,books,bases)
        r=prove(ev,d,book)
        cases.append(dict(seed=info['seed'],cell=info['cell'],**r))
        print(i,r['initial'],r['status'],r['states'],r['cpu'],flush=True)
    write('repeated.json',dict(cpu=time.process_time()-start,cases=cases))


if __name__=='__main__':
    main()
