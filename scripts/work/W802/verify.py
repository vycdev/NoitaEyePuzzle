"""Third replay from base-five digits and packet seeds, with no C++ statistic."""
import csv
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time
from run import c,states,permutations


def records(name):
    with (c.OUT/(name+'.tsv')).open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def obj(name):
    return json.loads((c.OUT/(name+'.json')).read_text())


def trial(rows,B,j,table):
    f = c.CELLS[j][2]
    frame = 'F2U0' if f==3 else 'F3U0'
    rec = {}
    for packet in rows:
        row = packet[:f+48]
        sim,fail = c.machine.y_machine(B,row,frame)
        deck = c.reset(B,row[:f])
        for t,g in enumerate(row[f:]):
            k = deck.index(g)
            if not k:
                assert fail==t
                return (-1,1)
            rec[bytes(row[f:f+t+1])] = k
            deck[k],deck[0] = deck[0],g
            deck = list(table[t][0](deck))
        assert fail is None
        # Compose tail permutations on original indices by literal gather.
        assert all(rec[bytes(row[f:f+t+1])]==table[t][1][sim[t]+1] for t in range(48))
    # Count by subtracting equal-length pairs, with rank included in the group key.
    def count(keys):
        return sum(n*(n-1)//2 for n in Counter(keys).values())
    return (count(rec.values())-count((len(w),k) for w,k in rec.items()),
            len(rec)*(len(rec)-1)//2-count(map(len,rec)))


def tables(root):
    from operator import itemgetter
    out=[]
    for j in range(0,12,2):
        tab = []
        order = c.I
        for perm in c.moves(j,root,length=48):
            take = itemgetter(*perm)
            tab.append((take,c.m.H.inv(order)))
            order = take(order)
        out.append(tab)
    return out


def evaluate(rows,B,tab):
    return [trial(rows,c.base(j,B),j,tab[j//2]) for j in range(12)]


def verify_row(r,vals):
    fr = [Fraction(*v) for v in vals]
    assert max(fr)==Fraction(int(r['num']),int(r['den']))
    assert [i for i,f in enumerate(fr) if f==max(fr)]==list(map(int,r['winners'].split(',')))
    assert int(r['illegal'])==sum(f<0 for f in fr)
    assert int(r['hit'])==(100*(1+max(int(r[s]) for s in ('geH','geS')))<=int(r['draws'])+1)
    if 'cell' in r:
        j = int(r['cell'])
        assert vals[j]==(int(r['given_num']),int(r['given_den']))
        assert int(r['rank'])==1+sum(f>fr[j] for f in fr)


def main(step):
    tic = time.monotonic()
    for path,val in obj('checks')['inputs'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==val
    tab = tables(c.START)
    if step=='power':
        rr = iter(records('power'))
        hist = Counter()
        for lang,act,i in product(('EN','FI'),(50,100),range(200)):
            tag = f'main-{lang}-{act}-{i}'
            for arm,rows,active,skips in c.pair(tag,lang,act/100,i%12):
                r = next(rr)
                assert r['tag']==tag+arm and int(r['active'])==active and int(r['skips'])==skips
                verify_row(r,evaluate(rows,c.BASE,tab))
                hist[lang,act,arm]+=int(r['hit'])
        assert next(rr,None) is None
        print(hist)
        for r in records('forks'):
            assert sum(int(r[str(i)]) for i in range(1,41))+int(r['censored'])==2000
            assert sum(int(r[str(i)]) for i in range(1,5))==int(r['le4'])
    elif step=='batch':
        rr = records('batch')
        assert len(rr)==16
        for r,(tag,rows,B) in zip(rr,c.batch()):
            assert tag==r['tag']
            verify_row(r,evaluate(rows,B,tab))
    elif step=='eyes':
        o = obj('eyes')
        rows = c.machine.load_trigrams()
        assert evaluate(rows,c.BASE,tab)==list(map(tuple,o['cells']))
        ref = max(Fraction(*z) for z in o['cells'])
        for s in 'HS':
            n = o['draws']
            if s=='H':
                menus = [([[b[i] for i in p] for b in c.BASE],tab) for p in permutations('eyes',n)]
            else:
                menus = ((c.BASE,tables(root)) for root in states('eyes',n))
            maxima = []
            illegal = [0]*12
            for decks,maps in menus:
                vals = evaluate(rows,decks,maps)
                maxima.append(max(Fraction(*v) for v in vals))
                for j,(a,b) in enumerate(vals):
                    illegal[j]+=a<0
            assert illegal==o[s]['illegal']
            assert o[s]['ge']==sum(x>=ref for x in maxima)
            assert o[s]['ties']==maxima.count(ref)
            assert o[s]['adjusted']==[sum(x>=Fraction(*v) for x in maxima) for v in o['cells']]
            print(s,o[s]['ge'],n,flush=True)
    else:
        raise ValueError(step)
    print(step,'third replay',time.monotonic()-tic)


if __name__=='__main__':
    main(sys.argv[1])
