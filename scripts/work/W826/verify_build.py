"""Regression checks for the two solvers later generalized and the note tables.
Reads saved branch counts. Does not select a new candidate or overwrite prior trials.
"""
import argparse
import json
import subprocess
from time import process_time
from model import I, OUT, ROOT, GEN, save, prepare, original
from widths import projected
from lookup import call as table_call
from free import call as digit_call,window,pack


def stored(name):
    return json.loads((OUT/(name+'.json')).read_text())


def examples():
    wires = I.L.eye_wires()
    assert {w[3] for w in wires}=={48,49}
    for cid in (24,25):
        c = original(cid)
        deck = list(c.B)
        deck.remove(5)
        assert [deck.index(g) for g in (48,49)]==[49,6]
        rows = [[r for r,row in enumerate(c.F) if y in row] for y in (49,6)]
        assert rows==[[5,6,9,13,15,20,21],[3,8,16,22]]
    c = original(6)
    ys = I.traces(c,wires)[0][0]
    assert ys[:5]==[65,5,47,61,13] and list(c.d[1:5])==[12,20,28,3]
    h = [0,1]
    for t,pair,keep in ((1,[12,13],[1]),(2,[22,23],[3]),(3,[4,5],[7]),(4,[17,18],[])):
        assert [(c.d[t]+x)%30 for x in h]==pair
        ok = [x for x,r in zip(h,pair) if ys[t] in c.F[r]]
        assert ok==keep
        h = [(2*x+b)%16 for x in ok for b in (0,1)]
    return [24,25,6]


def check_note(check_times=True):
    text = (ROOT/'notes/work/WORK_W826.md').read_text()
    report = stored('audit')
    main = stored('eyes')
    widths = stored('width_eyes')['records']['eyes']['cells']
    lines = []
    for q,r in zip(main['decisions'],widths):
        cuts = [max(map(int,x['first_cut'])) for x in q['Forward']['rows']]
        lines.append([q['id'],q['Forward']['starts'],*cuts,max(r['max_t'])])
    for row in lines:
        assert '| '+' | '.join(map(str,row))+' |' in text.replace('**',''),row
    fmt = lambda x:f'{x:,.2f}'
    costs = (*report['eyes']['cpu'],'total') if check_times else ()
    for name in costs:
        def cpu(k):
            return report[k]['cpu'][name] if name!='total' else report[k]['total_cpu']
        row = cpu('eyes')+cpu('comparisons')
        row_text = '| '+' | '.join(map(fmt,row))+' |'
        assert row_text.replace('0.00 |','0 |') in text.replace('**',''),row
    forks = stored('forks')['rows']
    for k in range(1,5):
        row = str(k)
        for i in (k-1,4+k-1):
            x = forks[i]['total']
            assert forks[i]['k']==k
            n = x['short']
            row+=f" | {int(x['median'])} | {n:,} ({100*n/x['n']:.2f}%)"
        assert '| '+row+' |' in text.replace('**',''),row
    return dict(cells=len(lines),costs=len(costs),forks=4)


def check_binaries():
    old_table = stored('lookup_eyes')['records']['eyes']
    old_forced = stored('forced_eyes')['records']['eyes']
    f_by_id = {q['id']:q['cases'] for q in old_forced}
    wires = I.L.eye_wires()
    cpu = [0.,0.]
    counts = [0,0]
    with subprocess.Popen([GEN/'lookup'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as tab, \
         subprocess.Popen([GEN/'force'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as dig:
        for (c,ys),old in zip(projected('eyes',wires,I.base.decks()),old_table):
            assert c.cid==old['id']
            for side in (0,1):
                row = table_call(tab,c,[s[:41-c.frame] for s in ys],8,side)
                assert row[:-1]==old['checks'][side][0][:-1]
                cpu[side] += row[-1]
                counts[0] += 1
            if c.cid in f_by_id:
                w = window(c,ys)
                data = pack(c,w)
                for m,u,a,b in f_by_id[c.cid]:
                    for side,ref in enumerate((a,b)):
                        row = digit_call(dig,c,w,m,u,3,side,data=data)
                        assert row[:-1]==ref[:-1]
                        counts[1] += 1
                        cpu[side] += row[-1]
        for proc in (tab,dig):
            proc.stdin.close()
            assert proc.wait()==0
    assert counts==[24,122]
    return dict(lookup=counts[0],permanent=counts[1],cpu=cpu)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new-timings',action='store_true',
                        help='Do not compare rerun CPU seconds to the original note.')
    args = parser.parse_args()
    prepare(True)
    tic = process_time()
    results = dict(note=check_note(not args.new_timings),examples=examples(),replay=check_binaries())
    results['driver']=process_time()-tic
    print(results)
    save('verification',results)
