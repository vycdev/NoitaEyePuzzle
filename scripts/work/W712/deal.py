"""Public c0 comparison, W688 controls and independent permutation checks."""
import collections
import csv
import importlib.util
import itertools
import json
import math
import time
from pathlib import Path
from history import R,save
from recording import P,A,S,schrage

spec=importlib.util.spec_from_file_location('w688_reference',Path('scripts/work/W688/independent.py'))
ref=importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
W=Path('results/work/W688')
C=4.656612875e-10
LABELS=list(range(83))
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']


def eyes():
    m=json.loads(Path('data/derived/messages.json').read_text())['messages']
    assert sorted(m,key=lambda k:m[k]['engine_id'])==NAMES
    vals={k:[] for k in NAMES}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            v=vals[r['message']]
            assert len(v)==int(r['index'])
            a,b,c=map(int,r['digits_base5'])
            assert max(a,b,c)<5
            v.append(25*a+5*b+c)
            assert v[-1]==int(r['value'])
    assert all(vals[k]==m[k]['values'] for k in NAMES)
    return [vals[k][0] for k in NAMES],list(map(len,vals.values()))


def pick(x,n,law):
    if law=='exact':
        return ((n-1)*x+P//2)//P
    if law=='floor':
        return n*x//P
    if law=='R':
        return int((n-1)*(x*C)+0.5)
    if law=='T':
        return int(n*(x*C))
    raise ValueError(law)


def compare(actual,want):
    bad=[i for i,(a,b) in enumerate(zip(actual,want)) if a!=b]
    k=min(len(actual),len(want))
    return dict(compared=k,equal=k-len(bad),first=[bad[0],actual[bad[0]],want[bad[0]]] if bad else None,
                full=list(actual)==list(want))


def more(s,n=10):
    a=[]
    for i in range(1,n+1):
        s=schrage(s)
        a.append(s)
    return a


def swap(deck,trace):
    for i,j in trace:
        deck[i],deck[j]=deck[j],deck[i]
    return deck


def positions(n,trace):
    # Carry every card's location through the transpositions, without deck updates.
    loc=list(range(n))
    for i,j in trace:
        loc=[j if x==i else i if x==j else x for x in loc]
    return [loc.index(x) for x in range(n)]


def control(law,count,c0):
    t=S
    draws=[]
    for i in range(82,82-count,-1):
        t=t*A%P
        j=pick(t,i+1,law)
        draws.append([t,j])
    ij=[(82-k,j) for k,(x,j) in enumerate(draws)]
    deck=swap(LABELS.copy(),ij)
    assert deck==positions(83,ij)
    x,alt,trace=ref.pop(S,83,count,law)
    assert t==x and alt==deck and draws==[list(d) for d in trace]
    more_ref=ref.more(S*pow(A,count,P)%P,82,law)
    extra=[[v,(v*C).hex(),pick(v,83,law)] for v in more(t)]
    assert extra==[[v,(q/ref.UNIT).hex(),j] for v,q,j in more_ref]
    data=dict(stop=t,deck=deck,draws=draws,next10=extra)
    saved=json.loads((W/'replay.json').read_text())
    assert data==saved['deals'][law][str(count)] and saved['eye']==c0
    return dict(**data,slots=compare(deck[74:],c0),chronological=compare(deck[74:][::-1],c0))


def small():
    rows=[]
    for n in range(1,7):
        for direction in ('down','up'):
            order=list(range(1,n))
            if direction=='down':
                order.reverse()
            perms=[]
            for js in itertools.product(*(range(i+1) for i in order)):
                tr=list(zip(order,js))
                a=swap(list(range(n)),tr)
                assert a==positions(n,tr)
                if direction=='down':
                    # Distinct-card erase by value, even on singleton.
                    deck=list(range(n))
                    out=[]
                    for i,j in tr+[(0,0)]:
                        assert len(deck)==i+1
                        x=deck[j]
                        deck[deck.index(x)]=deck[-1]
                        deck.pop()
                        out.append(x)
                        assert deck+out[::-1]==swap(list(range(n)),tr[:len(out)])
                    assert out==a[::-1]
                perms.append((a,tr))
            assert len(set(tuple(a) for a,_ in perms))==len(perms)==math.factorial(n)
            counts=collections.Counter()
            for a,_ in perms:
                for b,tr in perms:
                    combined=swap(a.copy(),tr)
                    assert [a[i] for i in b]==combined
                    counts[tuple(combined)]+=1
            assert len(counts)==len(perms) and set(counts.values())=={len(perms)}
            rows.append([n,direction,len(perms),sum(counts.values())])
    return rows


def main():
    c0,lens=eyes()
    data={law:{str(n):control(law,n,c0) for n in (9,82,83)} for law in ('exact','R','floor','T')}
    for k in ('9','82','83'):
        assert data['exact'][k]==data['R'][k] and data['floor'][k]==data['T'][k]
    stops=[data['exact'][str(n)]['stop'] for n in (9,82,83)]
    assert stops==[1465118639,278659395,1914101305]
    r=data['R']['82']
    t=data['T']['82']
    diff=[k+1 for k,(a,b) in enumerate(zip(r['draws'],t['draws'])) if a!=b]
    expected=dict(p=P,multiplier=A,initial_state=S,raw_draws=[x for x,j in r['draws']],
      i='82 down to 1',j=[j for x,j in r['draws']],deck=r['deck'],state_after_shuffle=r['stop'],
      c0_by_id=c0,match=r['deck'][-9:]==c0,random_inclusive_j=[j for x,j in t['draws']],
      inclusive_tail=t['deck'][-9:],differing_draw_numbers=diff)
    assert expected==json.loads(Path('results/work/W671/deck.json').read_text())
    assert r['slots']['full'] and not t['slots']['full'] and diff[0]==9
    prof=json.loads((W/'timeline.json').read_text())['profiles']
    old,later=[next(r for k,r in prof.items() if k.startswith(s)) for s in ('217562cf','1036cad2')]
    assert old['default']=='global' and not old['warm_global'] and not old['named']
    assert 'VectorRemove' in old['vector'] and '+0.5' in old['pm'][0]
    assert later['warm_local'] and 'i>=0' in later['named'] and 'high-low+1' in later['pm'][1]
    arg=ref.reverse(S)
    assert schrage(arg)==S
    direct=ref.pop(schrage(S),83,83,'T')
    assert direct[1]==json.loads((W/'replay.json').read_text())['direct_argument']['1']['T']['deck']
    rows=small()
    checks=dict(c0=c0,lengths=lens,stops=stops,controls={k:data[k] for k in ('R','T')},
               laws_at_S={'exact':'R','floor':'T'},differing_draws=diff,
               named_local=dict(argument=arg,after_warm=S,discarded=True,direct_S_tail=direct[1][-9:]),
               small=rows)
    save(R/'deal.json',checks)
    print(c0,lens,stops,diff,t['slots'],arg,direct[1][-9:],rows)


if __name__=='__main__':
    start=time.monotonic()
    main()
    print('elapsed',time.monotonic()-start)
