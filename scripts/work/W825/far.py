"""Fresh shifted comparison for the longer event, with exact anchor and start."""
from collections import Counter
from ctypes import c_int
from local825 import OUT
from packets import Case, WINDOW, SEED, insert
from data815 import CORE, select, model, physical, CELLS
from search import positions, extract, cap
from run import Timer
from screen import save
from cross import crossed, fast
from audit import exact
from limits import lib, certify

N = 4000
SECTION = f'{SEED}/far'
ARMS = ('RF','FF')
FIELDS = ('selected','exact','two','one','hard','hard_exact','any39','hard39','hard39_exact',
          'hit','only','span28','only28','matched_joins')


def test_start(ct,anchors,alt,audit=False):
    # Enumerate exactly which of the detected windows can reach 39.
    wins = set()
    for a in anchors:
        for w in positions(ct,a,39,reverse=not alt):
            rows = extract(ct,w,39)
            z = (c_int*4)()
            if lib.check(b''.join(rows),39,alt,2,z):
                wins.add(w)
                if audit and w==WINDOW:
                    certify(rows,tuple(z),2)
    return wins


def run_case(case,arm,i):
    tx = insert(case.base,crossed(case,arm,1))
    ct = model.encode(tx,case.key)
    anchors = select(ct)[0]
    v = fast(ct,anchors)
    if i<25 or v['any39']:
        assert ct==physical(tx,case.key)
        assert v==fast(ct,anchors,0)
    # The planted start can cover any of the first twelve subwindows,
    # including CORE. Thus if CORE was selected, any pass at WINDOW
    # is also a pass on the exact anchor.
    hit = v['hard'] and v['exact'] and v['any_window']
    only = span28 = False
    if hit:
        wins = test_start(ct,anchors,1,True)
        assert wins==test_start(ct,anchors,0) and WINDOW in wins and v['hard39_exact']
        only = len(wins)==1
        span28 = anchors[CORE]==28
    v.update(hit=hit,only=only,span28=span28,only28=only and span28,
             matched_joins=hit and len(anchors)==1)
    return sum(int(v[k])<<j for j,k in enumerate(FIELDS))


def unpack(bits):
    return {f:bool(bits>>j&1) for j,f in enumerate(FIELDS)}


def run():
    t = Timer()
    cells = {}
    for lang,act in CELLS:
        label = lang+str(act)
        summary = {k:Counter() for k in ARMS}
        pairs = Counter()
        flags = []
        for i in range(N):
            case = Case(lang,act,i,SECTION)
            bits = [run_case(case,k,i) for k in ARMS]
            flags.append(bits)
            for k,b in zip(ARMS,bits):
                summary[k].update(unpack(b))
            pairs[''.join(str(int(unpack(b)['hit'])) for b in bits)]+=1
            if (i+1)%500==0:
                print(label,i+1,[v['hit'] for v in summary.values()],t.end(),flush=True)
        test = exact(pairs['10'],pairs['01'])
        cells[label] = dict(stats=summary,pairs=pairs,test=test,
                        passes=pairs['10']>pairs['01'] and test['passes'],flags=flags)
        save('far',dict(fields=FIELDS,arms=ARMS,cells=cells,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
