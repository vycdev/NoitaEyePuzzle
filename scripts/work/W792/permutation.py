"""Follow-up 2. Test an arbitrary permutation chosen by the last printed glyph."""
from collections import Counter
import json
from random import Random
import subprocess
import sys

from common import (CELLS, GEN, OUT, W, frames, controls, event_list, label, order_for,
                    crosscheck, write, cpu, physical)
from eyes import problem
from practice import english, encode, books_for


def anchor_for(ev, d, order):
    # Most numerous pairings of unequal digits on the initial selector subset.
    counts = [Counter() for _ in range(83)]
    for t, a, s, o, g in ev:
        if s in order[:22]:
            counts[g][d[t]] += 1
    def merit(g):
        v = counts[g]
        return sum(v[i]*v[(i+1)%3] for i in range(3)), sum(v.values()), -g
    return max(range(83),key=merit)


def signed(ev,d,n,order,diff,seconds,anchor=None,hint='-',levels=None,masks=None):
    start = cpu()
    if masks is not None:
        anchor=-1
    if anchor is None:
        anchor = anchor_for(ev,d,order)
    levels = levels or len(order)
    # Remove exact repeat equations. Keep the original indices for independent replay.
    allowed = set(order[:levels])
    distinct = {}
    for idx, (t,a,s,o,g) in enumerate(ev):
        if s in allowed:
            distinct.setdefault((a,s,o,g,d[t] if masks is None else t),idx)
    keep = list(distinct.values())
    sub = [ev[i] for i in keep]
    request = [f'{n} {len(sub)} {len(d)} {len(order)} {seconds} {hint}',
               ' '.join(map(str,d)), ' '.join(map(str,order))]
    request.extend(' '.join(map(str,e)) for e in sub)
    if masks is not None:
        request.extend(f'{x} {y}' for x,y in masks)
    exe='signed' if masks is None else 'periodic'
    proc = subprocess.run([GEN/exe,str(anchor),str(levels),str(diff)],
                          input='\n'.join(request)+'\n',text=True,capture_output=True)
    assert proc.returncode==0, proc.stderr
    result=json.loads(proc.stdout)
    if result['closed']:
        path, *ids = result['sample'].split()
        terms = [(keep[abs(i)-1]+1)*(1 if i>0 else -1) for i in map(int,ids)]
        result['sample'] = path+' '+' '.join(map(str,terms))
        crosscheck(result['sample'],ev,d,order,n)
        slope=Counter()
        for i in terms:
            t,_,_,_,g=ev[abs(i)-1]
            slope[g]+=(1 if i>0 else -1)*d[t]
        if masks is None:
            assert [g for g,v in slope.items() if v%3] == [anchor]
        else:
            c=Counter()
            for i in terms:
                c[ev[abs(i)-1][0]]+=1 if i>0 else -1
            for m in range(1,13):
                assert all(sum(w for t,w in c.items() if t%m==r)%3==0 for r in range(m))
            for word in W.KEYWORDS:
                assert sum(w*ord(word[t%len(word)]) for t,w in c.items())%3==0
    result.update(anchor=anchor,unique_rows=len(sub),levels=levels,total_cpu=cpu()-start)
    return result


def compare(a,b):
    if a['status']=='TIME' or b['status']=='TIME':
        return 'UNKNOWN'
    for k in ('nodes','leaves','paths','closed','covered','depth','status','anchor'):
        assert a[k]==b[k], (k,a,b)
    return a['status']


def controls2():
    start=cpu()
    tiny=Counter()
    for n in (4,7):
        order=list(range(n))
        for j in (1,2):
            for value in (1,2):
                y=[[n-1]*5]
                cards=[physical(list(range(n+1)), y[0])]
                ev=event_list(y,cards,j)
                d=[0,0,0,0,value]
                r=[signed(ev,d,n,order,b,1,anchor=cards[0][1]) for b in (0,1)]
                assert compare(*r)=='EMPTY'
                tiny['clash']+=1
                d[-1]=0
                r=[signed(ev,d,n,order,b,1,anchor=cards[0][1]) for b in (0,1)]
                assert compare(*r)=='UNKNOWN' and r[0]['leaves']==1
                tiny['constant_survives']+=1
        groups=books_for(n)
        for i in range(24):
            rng=Random(792800+n*100+i)
            deck=list(range(n+1))
            rng.shuffle(deck)
            letters,tags=rng.choice(groups)
            profiles=[(rng.randrange(2),rng.randrange(3),rng.randrange(3)) for _ in range((n-1)//3)]
            book=letters,tags,profiles
            d=[rng.randrange(3) for _ in range(21)]
            g=[rng.randrange(3) for _ in deck]
            signs=[rng.choice([1,2]) for _ in deck]
            j=1+i%2
            x=[[rng.randrange(len(profiles)) for _ in d] for _ in range(3)]
            y,cards=encode(n,rng,x,book,deck,j,d,g,signs)
            ev=event_list(y,cards,j)
            order=order_for(ev)
            bits=[profiles[letters[r]][0] for r in order]
            hint=''.join(str(v^bits[0]) for v in bits)
            r=[signed(ev,d,n,order,b,1,hint=hint) for b in (0,1)]
            assert compare(*r)=='UNKNOWN' and r[0]['leaves']==1
            tiny['true_branch']+=1
    bases,books=frames.decks(),english()
    cases=[]
    null_cpu=[0.,0.]
    for i,cell in enumerate(CELLS):
        rng=Random(792900+i)
        name,frame,j,stopname,stop,fn=cell
        x,_,_=controls.draw(books,rng,frame,3,'EN')
        d=W.stream(stop,fn,max(map(len,x)))
        deck=frames.initial(bases[name],frame)
        G=[rng.randrange(3) for _ in deck]
        signs=[rng.choice([-1,1]) for _ in deck]
        profiles=[(rng.randrange(2),rng.randrange(3),rng.randrange(3)) for _ in range(27)]
        table=[(l,t) for l in range(27) for t in range(3)]+[(26,0)]
        rng.shuffle(table)
        book=[l for l,t in table],[t for l,t in table],profiles
        y,cards=encode(82,rng,x,book,deck,j,d,G,signs)
        assert all(any(k in z for z in y) for k,v in enumerate(table) if v==(26,0))
        controls.roundtrip(bases[name],frame,1,y,table,x)
        ev=event_list(y,cards,j)
        permutations=[tuple((v+a*t)%3 for t in range(3)) for v,a in zip(G,signs)]
        assert len(set(permutations))==6
        for t,a,s,o,g in ev:
            b=profiles[table[s][0]][0]
            assert (table[a][1]-profiles[table[o][0]][1+b])%3 == permutations[g][d[t]]
        order=order_for(ev)
        bits=[profiles[table[r][0]][0] for r in order]
        hint=''.join(str(v^bits[0]) for v in bits)
        pos=[signed(ev,d,82,order,b,2,hint=hint) for b in (0,1)]
        assert compare(*pos)=='UNKNOWN' and pos[0]['leaves']==1
        wrong=W.stream(stop,'RF'.replace(fn,''),len(d))
        neg=[signed(ev,wrong,82,order,b,15) for b in (0,1)]
        for b in (0,1):
            null_cpu[b]+=neg[b]['total_cpu']
        status=compare(*neg)
        cases.append(dict(cell=label(cell),seed=792900+i,events=len(ev),order=order,
                          selectors_supplied_survived=True,negative=status,walks=neg))
        print(i,status,neg[0]['nodes'],null_cpu,flush=True)
    write('signed_practice.json',dict(cpu=cpu()-start,null_cpu=null_cpu,tiny=tiny,cases=cases))


def walk(diff):
    msgs,bases=frames.inputs(),frames.decks()
    plans=json.loads((OUT/'orders.json').read_text())['cases']
    used=0
    cases=[]
    # Shorter expected searches first. Reallocate unspent CPU to harder cases.
    ids=sorted(range(len(CELLS)),key=lambda i:-plans[i]['scores'][6])
    start=cpu()
    for i in ids:
        cell=CELLS[i]
        packet,ev,d=problem(cell,msgs,bases)
        order=plans[i]['order']
        assert plans[i]['cell']==label(cell) and sorted(order)==list(range(82))
        budget=(1390-used)/(len(CELLS)-len(cases))
        r=signed(ev,d,82,order,diff,budget,levels=32)
        used+=r['total_cpu']
        print(i,label(cell),r['status'],r['nodes'],r['depth'],r['unique_rows'],r['total_cpu'],used,flush=True)
        cases.append(dict(cell=label(cell),**r))
        write(f'signed_{diff}.json',dict(cpu=cpu()-start,cases=cases))


def check():
    rows=[json.loads((OUT/f'signed_{b}.json').read_text())['cases'] for b in (0,1)]
    assert len(rows[0])==len(rows[1])==12
    for a,b in zip(*rows):
        assert a['cell']==b['cell']
        print(a['cell'],compare(a,b),a['closed'],a['min_depth'],a['depth'])


if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='practice':
        controls2()
    elif cmd=='check':
        check()
    else:
        walk(int(cmd))
