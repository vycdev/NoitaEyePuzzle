"""Exact shared-slot comparison and further clock tests for unresolved rows."""
import json
import subprocess
from time import perf_counter
from ports import DECK, GEN, OUT, turns, wires, write
from shared import test
from tight import lib


def slots():
    conflicts={}
    for size in (27,30):
        failures=[]
        for stop,(d,_) in DECK.items():
            bank=turns(size,True)
            # Direct physical list generation and independent slot inversion.
            rows=[(d[r:]+d[:r]).replace(bytes([5]),b'') for r in bank]
            for labels in ({48,49},{rows[0][70],rows[3][70]}):
                match={j for j in range(82) if labels<={row[j] for row in rows}}
                hole=d.index(5)
                via=set.intersection(*[{(d.index(y)-(d.index(y)>hole)-r+(r>hole))%82
                                         for r in bank} for y in labels])
                assert via==match
                if labels=={48,49}:
                    if not match:
                        failures.append(stop)
                else:
                    assert 70 in match
            assert rows[0][70]!=rows[3][70]
        conflicts[size]=failures
    return conflicts


def main():
    before=perf_counter()
    checks=test(lib.checkExact,96)
    omitted=slots()
    print(checks,omitted,flush=True)
    interim=perf_counter()
    _,lines=wires()
    data=[]
    targets=json.loads((OUT/'tight.json').read_text())['rows']
    first=json.loads((OUT/'shared.json').read_text())['rows']
    assert len(targets)==592 and len(first)==1480
    open_before={tuple(v[:4]) for v in first if v[4] and v[7]}
    assert not any(v[7] for v in first if not v[4])
    with subprocess.Popen([str(GEN/'residual')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for record in targets:
            if not any(record[6:8]) or tuple(record[:4]) not in open_before:continue
            stop,start,keep,size=record[:4]
            print(start,keep,size,1,*DECK[stop][0],file=proc.stdin)
            for line in lines:
                assert len(line)>=start+96
                print(*line[start-1:start+96],file=proc.stdin)
            proc.stdin.flush()
            vals=list(map(int,proc.stdout.readline().split()))
            assert len(vals)==102
            hist={str(t+start):n for t,n in enumerate(vals[6:]) if n}
            assert sum(hist.values())==vals[1]
            data.append([stop,start,keep,size,*vals[:6],hist])
            print(data[-1][:10],round(perf_counter()-interim,3),flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    write('residual.json',dict(controls=checks,c3_slot_conflicts=omitted,
          rows=data,control_s=interim-before,test_s=perf_counter()-interim,
          fields='stop start keep size nodes leaves open compatible depth exact_checks clocks'.split()))


if __name__=='__main__':
    main()
