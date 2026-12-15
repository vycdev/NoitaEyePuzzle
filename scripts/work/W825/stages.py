"""Mechanism check for the farther word on the fixed Follow-up 7 packets."""
from collections import Counter
import json
from ctypes import c_int
from local825 import OUT
from data815 import model, CELLS, CORE, physical
from packets import Case, insert, WINDOW
from search import positions, extract, cap
from run import Timer
from screen import save
from cross import crossed
from bounded import compile_route
from far import ARMS, SECTION, N, unpack


def check(lib,rows,alt,k):
    arg = b''.join(rows if alt else rows[::-1])
    return bool(lib.check(arg,len(rows[0]),alt,k,(c_int*4)()))


def fixed(lib,ct,alt):
    mask = 0
    for w in positions(ct,CORE,35,reverse=not alt):
        if check(lib,extract(ct,w,35),alt,1):
            mask |= 1<<(63-w[0][1])
    long = check(lib,extract(ct,WINDOW,39),alt,2)
    return mask,long


def compare(lib,case,i,trial,counts,loss):
    events = [unpack(x) for x in trial]
    packets = []
    outcomes = []
    for arm,a in zip(ARMS,events):
        tx = insert(case.base,crossed(case,arm,1))
        ct = model.encode(tx,case.key)
        packets.append(ct)
        u = fixed(lib,ct,1)
        assert u==fixed(lib,ct,0)
        mask,long = u
        given = long and not mask
        assert not a['hit'] or given
        if a['exact']:
            assert not mask or a['one']
            assert a['hit']==(long and not a['one'])
        if given or i<25:
            assert ct==physical(tx,case.key)
        outcomes.append((mask,long,given))
        counts[arm].update(n=1,blind=a['hit'],long=long,cheap=bool(mask),
                cheap_tail=bool(mask&127),extra_cheap=(mask==128),given=given,
                given_lost_anchor=given and not a['exact'],
                given_lost_other=given and a['exact'] and a['one'],
                tail_without_cheap=long and not (mask&127))
    for p,c in CORE:
        a,b = [v[p][c-6:] for v in packets]
        assert len(set(a))==len(set(b))==len(set(zip(a,b)))
    (u,aa,x),(v,bb,y) = outcomes
    assert (u^v)&127==0
    loss.update(cheap_changes=u!=v,long_changes=aa!=bb,
                given_RF=x and not y,given_FF=y and not x)
    for k in (0,1):
        a,b = events[k],events[1-k]
        if a['hit'] and not b['hit']:
            typ = 'anchor' if not b['exact'] else 'cheap' if b['one'] else 'start'
            loss[ARMS[k]+'_wins_'+typ]+=1


def run():
    t = Timer()
    lib = compile_route()
    controls = json.loads((OUT/'bounded.json').read_text())
    out = {}
    for lang,act in CELLS:
        label = lang+str(act)
        rows = controls['cells'][label]['flags']
        assert len(rows)==N
        tally = {arm:Counter() for arm in ARMS}
        loss = Counter()
        for i,row in enumerate(rows):
            compare(lib,Case(lang,act,i,SECTION),i,row,tally,loss)
            if (i+1)%1000==0:
                print(label,i+1,[d['given'] for d in tally.values()],t.end(),flush=True)
        for arm,d in tally.items():
            assert d['given']==d['blind']+d['given_lost_anchor']+d['given_lost_other']
            assert d['blind']==controls['cells'][label]['stats'][arm]['hit']
        out[label] = dict(tally=tally,loss=loss)
        save('stages',dict(results=out,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
