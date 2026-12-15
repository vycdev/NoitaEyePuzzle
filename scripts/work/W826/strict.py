"""Recheck the weak positive upper bounds with a shared c25 register."""
import json
from time import process_time
import subprocess
from collections import Counter
import free
from model import I, OUT, GEN, save, prepare
from widths import projected
from free import pack,window


def exact(c,w,m,u,join,d):
    all_h = (1<<m)
    common = set(range(all_h))
    for p,s in enumerate(w):
        live = set(range(all_h))
        for t in range(len(s)-1,-1,-1):
            live = {h for h in range(all_h) if s[t] in c.F[(d[t]+u*h)%c.A]
                    and any((2*h+b)%all_h in live for b in (0,1))}
        if not live: return False
        if p<join: common &= live
    return bool(common)


def rerun(proc,which,tests):
    source = json.loads((OUT/('free_'+which+'.json')).read_text())['records']
    # Pair frame aliases directly from the first check. Only the earlier
    # positive bounds need a second decision.
    remain = sum(a[0]==b[0]==1 for cells in source.values() for cell in cells
                 for _,_,a,b in cell.get('cases',[]))
    cpu = [0.,0.]
    cap = 12 if which=='compare' else 60
    tic = process_time()
    records = {}
    for tag,wires,decks in I.packets():
        if tag not in source: continue
        need = {q['id']:q for q in source[tag] if any(a[0]==b[0]==1 for _,_,a,b in q.get('cases',[]))}
        rows = []
        for c,ys in projected(tag,wires,decks):
            if c.cid not in need: continue
            old = need[c.cid]['cases']
            balance = [2000000-sum(q[i+2][1] for q in old) for i in (0,1)]
            w = window(c,ys)
            data = pack(c,w)
            out = []
            for m,u,a,b in old:
                if a[0]!=1 or b[0]!=1: continue
                pair = []
                for i in (0,1):
                    sec = (cap-cpu[i])/remain
                    if sec<=0 or balance[i]<=0: row = [-2,0,0,0,0,-1,0.]
                    else: row = free.call(proc,c,w,m,u,3,i,balance[i],sec,data=data)
                    balance[i] -= row[1]
                    cpu[i] += row[-1]
                    pair.append(row)
                x,y = pair
                if x[0]>=0 and y[0]>=0: assert x[0]==y[0]
                out.append([m,u,*pair])
                remain -= 1
            rows.append(dict(id=c.cid,cases=out))
        records[tag] = rows
        print(tag,Counter((a[0],b[0]) for q in rows for m,u,a,b in q['cases']),cpu,flush=True)
    assert remain==0
    save('strict_'+which,dict(records=records,controls=tests,driver=process_time()-tic,cpu=cpu))


if __name__=='__main__':
    prepare(True)
    free.verify = exact
    with subprocess.Popen([GEN/'strict'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        tests = free.checks(proc)
        print(tests,flush=True)
        for group in ('compare','eyes'): rerun(proc,group,tests)
        proc.stdin.close()
        assert proc.wait()==0
