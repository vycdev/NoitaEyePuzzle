"""W762's short word space and predecessor correction, simultaneously."""
import json
from random import Random
import sys
from common import CELLS, OUT, W, controls, frames, cpu, event_list, label, order_for, verify, write
from practice import english, encode
from eyes import problem
from permutation import signed, compare


def features(num):
    seq=[W.kw_word(word) for word in W.KEYWORDS]
    masks=[]
    for t in range(num):
        v=[int(t%m==r) for m in range(7,13) for r in range(1,m)]
        v.extend(word[t%len(word)] for word in seq)
        assert len(v)==59
        masks.append(tuple(sum(1<<i for i,x in enumerate(v) if x==sign) for sign in (1,2)))
    return masks


def word_controls():
    start=cpu()
    bases,books=frames.decks(),english()
    cases=[]
    used=[0.,0.]
    for i,cell in enumerate(CELLS):
        rng=Random(792950+i)
        name,frame,j,_,stop,fn=cell
        x,_,_=controls.draw(books,rng,frame,3,'EN')
        d=W.stream(stop,fn,max(map(len,x)))
        deck=frames.initial(bases[name],frame)
        g=[rng.randrange(3) for _ in deck]
        profiles=[(rng.randrange(2),rng.randrange(3),rng.randrange(3)) for _ in range(27)]
        table=[(l,t) for l in range(27) for t in range(3)]+[(26,1)]
        rng.shuffle(table)
        book=[l for l,t in table],[t for l,t in table],profiles
        words=[[rng.randrange(3) for _ in range(m)] for m in range(1,13)]
        words.extend([[k*ord(c)%3 for c in word] for word in W.KEYWORDS for k in [rng.randrange(3)]])
        actual=[(v+sum(w[t%len(w)] for w in words))%3 for t,v in enumerate(d)]
        assert set(g)=={0,1,2} and len(set((a-b)%3 for a,b in zip(actual,d)))>1
        y,cards=encode(82,rng,x,book,deck,j,actual,g)
        assert all(any(k in z for z in y) for k,v in enumerate(table) if v==(26,1))
        controls.roundtrip(bases[name],frame,1,y,table,x)
        ev=event_list(y,cards,j)
        verify(book,ev,actual,(deck,y,cards,j),g)
        order=order_for(ev)
        bits=[profiles[table[r][0]][0] for r in order]
        hint=''.join(str(v^bits[0]) for v in bits)
        masks=features(len(d))
        pos=[signed(ev,d,82,order,b,2,hint=hint,masks=masks) for b in (0,1)]
        assert compare(*pos)=='UNKNOWN' and pos[0]['leaves']==1
        wrong=W.stream(stop,'RF'.replace(fn,''),len(d))
        neg=[signed(ev,wrong,82,order,b,10,masks=masks) for b in (0,1)]
        for b in (0,1):
            used[b]+=neg[b]['total_cpu']
        status=compare(*neg)
        cases.append(dict(cell=label(cell),seed=792950+i,order=order,
                          selectors_supplied_survived=True,negative=status,walks=neg))
        print(i,status,neg[0]['nodes'],used,flush=True)
    write('word_practice.json',dict(cpu=cpu()-start,null_cpu=used,cases=cases))


def prior(b):
    def get(name):
        return json.loads((OUT/(name+'.json')).read_text())
    return (get('eyes')['cpu'] + get('orders')['cpu'] +
            get(f'signed_{b}')['cpu'] + get(f'full_{b}')['cpu'])


def walk(diff):
    # Include the CPU of *both* short primary walks in each allowance and
    # reserve an extra 25 seconds for ordering trials and launch overhead.
    available=1475-max(prior(0),prior(1))
    print('available',available,flush=True)
    assert available>=320
    start=cpu()
    msgs,bases=frames.inputs(),frames.decks()
    cases=[]
    primary=json.loads((OUT/'eyes.json').read_text())['cases']
    costs={c['cell']:c['explicit']['nodes'] for c in primary}
    for i,cell in enumerate(sorted(CELLS,key=lambda c:costs[label(c)])):
        _,ev,d=problem(cell,msgs,bases)
        order=order_for(ev)
        seconds=(available-(cpu()-start))/(12-i)
        r=signed(ev,d,82,order,diff,seconds,levels=32,masks=features(len(d)))
        print(i,label(cell),r['status'],r['nodes'],r['depth'],r['total_cpu'],flush=True)
        cases.append(dict(cell=label(cell),order=order,**r))
        write(f'word_{diff}.json',dict(available=available,cpu=cpu()-start,cases=cases))


def check():
    rows=[json.loads((OUT/f'word_{b}.json').read_text())['cases'] for b in (0,1)]
    assert len(rows[0])==len(rows[1])==12
    for a,b in zip(*rows):
        assert a['cell']==b['cell'] and a['order']==b['order']
        print(a['cell'],compare(a,b),a['closed'],a['min_depth'],a['depth'])


if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='practice':
        word_controls()
    elif cmd=='check':
        check()
    else:
        walk(int(cmd))
