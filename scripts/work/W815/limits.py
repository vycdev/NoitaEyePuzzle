"""Sensitivity to the maximum number of exchanges per substituted panel."""
from collections import Counter
import json
from ctypes import CDLL, c_int, c_char_p, POINTER
from data815 import TMP, OUT, ARMS, CELLS, packet, model, select
from prepare import HERE
from census import focus_cases
from search import positions,extract,cap
from run import save, Timer

lib=CDLL(str(TMP/'limits.so'))
ptr=POINTER(c_int)
lib.check.argtypes=[c_char_p,c_int,c_int,c_int,ptr]
lib.check.restype=c_int
lib.marked.argtypes=[c_char_p,c_int,c_int,ptr]
lib.marked.restype=c_int
BUDGETS=(0,1,2,83)
checkers={}
for k in BUDGETS:
    code=(HERE/'charts.py').read_text()
    for before,after in [('>2','>budget'),('<=2','<=budget'),('cost-2','cost-budget')]:
        assert before in code
        code=code.replace(before,after)
    checkers[k]=dict(budget=k)
    exec(compile(code,'budget_charts','exec'),checkers[k])


def certify(rows,cuts,k):
    helper=checkers[k]
    status,state=helper['materialize'](rows,cuts)
    assert status==4
    part=helper['complete'](state)
    assert part is not None
    return helper['certificate'](rows,cuts,state,part)['costs']


def at(ct,loc,n,k,alt=1,check=False):
    for w in positions(ct,loc,n,reverse=not alt):
        rows=extract(ct,w,n)
        cuts=(c_int*4)()
        if lib.check(b''.join(rows if alt else rows[::-1]),n,alt,k,cuts):
            z=tuple(cuts) if alt else tuple(reversed(cuts))
            costs=certify(rows,z,k) if check else None
            return w,z,costs
    return None


def maximum(ct,loc,k):
    lo=27
    hi=1+min(c-50 for p,c in loc)+min(len(ct[p])-c for p,c in loc)
    while hi>lo+1:
        mid=(lo+hi)//2
        if at(ct,loc,mid,k):
            lo=mid
        else:
            hi=mid
    assert at(ct,loc,lo+1,k,alt=0) is None
    witness=at(ct,loc,lo,k,alt=0,check=True)
    assert witness is not None
    return lo,witness


def run():
    t=Timer()
    results={}
    for name,ct,tx,info in focus_cases():
        v=next(iter(select(ct)[0]))
        bounds={k:maximum(ct,v,k) for k in BUDGETS}
        assert bounds[2][0]==info['maxima'][2]
        print(name,bounds,flush=True)
        results[name]=bounds
    save('limits',dict(results=results,timing=t.end()))
    cells={}
    for cell in CELLS:
        label=cell[0]+str(cell[1])
        logs=json.loads((OUT/(label+'.json')).read_text())
        stats={x:Counter() for x in ARMS}
        for i in range(300):
            texts,loc,cuts,k,_=packet(*cell,i)
            for j,arm in enumerate(ARMS,3):
                ct=model.encode(texts[arm],k)
                if arm=='long':
                    assert lib.marked(b''.join(extract(ct,loc,35)),35,83,(c_int*4)(*cuts))==5
                found=[]
                anchors=select(ct)[0]
                for b in BUDGETS:
                    decision=any(at(ct,v,35,b,check=i<5) for v in anchors)
                    if i<10:
                        assert decision==any(at(ct,v,35,b,alt=0) for v in anchors)
                    stats[arm][b]+=decision
                    found.append(decision)
                assert found==sorted(found) and found[2]==(logs[i][j][1][2]>=35)
            if (i+1)%100==0:
                print(label,i+1,t.end()['cpu'],flush=True)
        cells[label]=stats
        print(label,stats,flush=True)
        save('limits',dict(results=results,cells=cells,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
