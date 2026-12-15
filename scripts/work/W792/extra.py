"""Follow-up 1. Independent existence test for the full practice books."""
from random import Random
import sys

from common import (CELLS, GEN, EXES, checkcert, indexed, frames, label, pair, cpu, write)
from eyes import problem
from practice import planted, english


def hidden():
    start = cpu()
    bases, books = frames.decks(), english()
    rows = []
    for i in range(36):
        info, packet, ev, d, _ = planted(i, books, bases)
        r = pair(ev,d,82,10,packet=packet)
        assert r['status'] != 'EMPTY'
        rows.append(dict(seed=info['seed'],cell=info['cell'],**r))
        print(i, info['cell'], r['status'], r['explicit']['leaves'], r['explicit']['nodes'],
              r['explicit']['total_cpu'], flush=True)
    write('hidden.json',dict(cpu=cpu()-start,cases=rows))


def tamper(result, ev, d):
    terms = result['sample'].split()
    bits = terms.pop(0)
    rows, digits = indexed(ev,d,82)
    order = result['order']
    scratch = GEN/'test.txt'
    def check(lines):
        try:
            scratch.write_text(''.join(lines))
            return checkcert.check(scratch,rows,digits,order,1,83)
        except AssertionError:
            return False
        finally:
            scratch.unlink(missing_ok=True)
    def line(path, ids):
        return 'C '+path+' '+' '.join(f'{abs(i)-1}:{1 if i>0 else 2}' for i in ids)+'\n'
    values = list(map(int,terms))
    good = line(bits,values)
    assert check([good])['closed']==1
    assert not check([good,good])
    assert not check([])['kraft_complete']
    values[0] *= -1
    assert not check([line(bits,values)])
    # A two-branch tree with a clash independently of the second bit.
    rows = [(0,0,0,0),(83,0,0,0)]
    order = [0,1]
    fixture = [line('00',[1,-2]),line('01',[1,-2])]
    assert check(fixture)['kraft_complete']
    assert not check(fixture[:1])['kraft_complete']
    assert not check([fixture[1]]*2)


def permuted():
    start = cpu()
    bases, msgs = frames.decks(), frames.inputs()
    used = {k:0 for k in EXES}
    rows = []
    for i,cell in enumerate(CELLS):
        fixed = {66,5,bases[cell[0]][0]}
        symbols = sorted(set(range(83))-fixed)
        seed = 792700+i
        perm = symbols[:]
        Random(seed).shuffle(perm)
        translate = dict(zip(symbols,perm))
        packet, ev, d = problem(cell,[z[:1]+[translate.get(x,x) for x in z[1:]] for z in msgs],bases)
        seconds = (178-max(used.values()))/(12-i)
        r = pair(ev,d,82,seconds,packet=packet)
        for key in EXES:
            used[key] += r[key]['total_cpu']
            if r[key]['closed']:
                tamper(dict(sample=r[key]['sample'],order=r['order']),ev,d)
        rows.append(dict(seed=seed,cell=label(cell),**r))
        print(i,label(cell),r['status'],r['explicit']['nodes'],used,flush=True)
    write('permuted.json',dict(cpu=cpu()-start,per_walk=used,cases=rows))


if __name__ == '__main__':
    for action in sys.argv[1:]:
        {'hidden':hidden,'permuted':permuted}[action]()
