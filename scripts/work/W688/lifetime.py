"""Route by dated API, separating published helpers from caller-written code."""
import time
import json
from replay import (R,S,A,P,SIZES,RULES,ii,save,checked,digest,seed,eyes,
                    next_pm,pick,fast)
from census import head,back


def twice(prior,second,kind):
    # Gather a second permutation through the first and independently deal
    # onto the already permuted array by direct physical swaps.
    b=ii.pop(second,83,83,kind)[1]
    result=[prior[j] for j in b]
    physical=prior[:]
    for i in range(82,-1,-1):
        second=next_pm(second)
        j=pick(second,i,kind)
        physical[i],physical[j]=physical[j],physical[i]
    assert physical==result
    return result


def repeat(target):
    rows=[]
    for rule in RULES:
        for n in (9,83):
            for k in (n-1,n):
                s=S*pow(A,-k,P)%P
                pre=checked(s,n,k,rule)
                assert pre['stop']==S
                if n==83:
                    deck=twice(pre['deck'],S,rule)
                    rows.append(dict(rule=rule,n=n,k=k,start=s,tail=deck[74:],ok=deck[74:]==target))
                else:
                    order=pre['deck']
                    seq=checked(S,83,83,rule)['deck'][74:]
                    rev=[order.index(i) for i in range(n)]
                    ordered=[seq[i] for i in order]
                    inverse=[seq[i] for i in rev]
                    u=[None]*n
                    for i,j in enumerate(order):
                        u[j]=seq[i]
                    assert u==inverse and [u[j] for j in order]==seq
                    assert list(map(seq.index,ordered))==order
                    rows.append(dict(rule=rule,n=n,k=k,start=s,order=order,
                                     gathered=ordered,scattered=inverse,ok=[ordered==target,inverse==target]))
    return rows


class LocalShuffle:
    """The object holds no RNG. A call allocates a fresh local and discards it."""
    def __init__(self,half):
        self.half=half

    def call(self,n,arg):
        assert 1<=arg<=P
        start=seed(arg,self.half)
        w=next_pm(start)
        assert w==ii.advance(ii.normalize(arg,self.half))
        path=checked(w,n,n,'T')
        return dict(warm_state=w,consumed=n+1,trace=path)


def restart():
    report=[]
    for half in (False,True):
        helper=LocalShuffle(half)
        for arg in (1,S,ii.reverse(S),P-1,P):
            original=helper.call(83,arg)
            for n in SIZES:
                pre=helper.call(n,arg)
                second=helper.call(83,arg)
                assert second==original
                # A global object, after its own explicit setter, has no reference
                # to the local one. Replay its independent, unadvanced stream.
                g=checked(seed(arg,half),83,83,'T')
                continuation=checked(pre['trace']['stop'],83,83,'T')
                row=dict(argument=arg,half=half,n=n,prior_consumed=pre['consumed'],
                         prior_digest=digest(pre),second_digest=digest(second),
                         fresh_tail=second['trace']['deck'][74:],global_tail=g['deck'][74:],
                         continued_same=continuation==second['trace'])
                if n==83:
                    row['same_array']=twice(pre['trace']['deck'],second['warm_state'],'T')[74:]
                report.append(row)
    return report


def chronological(target):
    out=[]
    for s in (None,1,P-1):
        # From first removal to ninth, in chronological order.
        seq=target if s is None else ii.pop(s,83,9,'T')[1][74:][::-1]
        counts,hits=head(seq[::-1],'T')
        assert hits==back(seq[::-1],'T')
        assert s is None or s in hits
        for x in hits:
            assert checked(x,83,9,'T')['deck'][74:][::-1]==seq
        out.append(dict(plant=s,chronological=seq,counts=counts,hits=hits))
    return out


def dispatch():
    requested=json.loads((R/'source.json').read_text())['files']
    profiles=json.loads((R/'timeline.json').read_text())['profiles']
    rows={}
    for s in requested:
        p=profiles[s]
        rule='R' if '0.5' in p['template'] else 'T'
        entries={}
        def add(call,route,mode,warm,singleton):
            arg=ii.reverse(S) if warm else S
            z=next_pm(seed(arg,p['half'])) if warm else seed(arg,p['half'])
            assert z==S
            consumed=83 if singleton else 82
            aligned=checked(z,83,consumed,mode)
            direct=checked(next_pm(S) if warm else S,83,consumed,mode)
            entries[call]=dict(origin=route,rule=mode,warm=warm,aligned_argument=arg,
                               direct_S_tail=direct['deck'][74:],tail=aligned['deck'][74:],
                               stop=aligned['stop'],draws_from_seed=consumed+warm,
                               ten_after=[d[0] for d in aligned['next10']])
        if p['default']=='global':
            add('free Random','manual',rule,0,False)
        else:
            assert p['default'] in ('fast','C')
            entries['free Random']=dict(origin='manual',rule=p['default'],
                     wrapping_model_only=fast(S,0)['tail'])
        add('global template','manual',rule,0,False)
        if p['pm']:
            add('explicit global','manual',rule,0,False)
            add('explicit local','manual',rule,int(p['warm_local']),False)
        if 'VectorRemove' in p['vector']:
            add('free pick + VectorRemove','manual',rule,0,True)
        if p['pick']:
            add('VectorRandomElement + VectorRemove','composed',rule,0,True)
        if p['named']:
            add('VectorShuffle','named',rule,1,True)
        rows[s]=entries
    return rows


if __name__=='__main__':
    a=time.monotonic()
    t=eyes()
    r=repeat(t)
    rs=restart()
    ch=chronological(t)
    d=dispatch()
    print('chronological',ch)
    print('same-array or reordered',r)
    print('restarts',len(rs),[x for x in rs if x.get('n')==83 and x['argument']==ii.reverse(S)])
    save('lifetime.json',dict(dispatch=d,continued=r,fresh=rs,chronological=ch,elapsed_s=time.monotonic()-a))
