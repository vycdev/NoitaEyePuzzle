"""Follow-up 6 final decisions. One process per route. All comparisons first."""
import json
from time import process_time
import subprocess
import sys
from model import I, OUT, GEN, save, prepare
from binding import tests,request
from widths import projected


def measure(proc,side,which):
    tags = ['eyes'] if which=='eyes' else [k+str(i) for k in ('R','H') for i in range(8)]
    n = sum(len(json.loads((OUT/(tag+'.json')).read_text())['decisions']) for tag in tags)
    start = process_time()
    cpu = 0.
    records = {}
    cap = 900 if which=='eyes' else 130
    for tag,w,decks in I.packets():
        if tag not in tags: continue
        rows = []
        for c,ys in projected(tag,w,decks):
            seconds = (cap-cpu)/n
            remaining = 2_000_000
            phases = []
            for z in ([s[:41-c.frame] for s in ys],ys):
                result = request(proc,c,z,16,side,max(0,seconds),remaining)
                phases.append(result)
                seconds -= result[-1]
                remaining -= result[1]
                cpu += result[-1]
                if result[0]!=1: break
            rows.append(dict(id=c.cid,checks=phases))
            n -= 1
            print(tag,c.cid,side,phases,round(cpu,4),flush=True)
        records[tag] = rows
    assert n==0
    return dict(records=records,driver=process_time()-start,cpu=cpu)


if __name__=='__main__':
    side = int(sys.argv[1])
    which = sys.argv[2]
    # The driver is launched after prepare(True) in a single process.
    with subprocess.Popen([GEN/'pairs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        if which=='controls':
            save('pair_controls',tests(proc))
        else:
            assert (OUT/'pair_controls.json').exists()
            if which=='eyes':
                assert all((OUT/('pair_compare'+str(k)+'.json')).exists() for k in (0,1))
            save('pair_'+which+str(side),measure(proc,side,which))
        proc.stdin.close()
        assert proc.wait()==0
