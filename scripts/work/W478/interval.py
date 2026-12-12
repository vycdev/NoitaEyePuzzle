"""Validate the interval relaxation and reconcile both full row enumerations."""
from trial import OUT, MENU, data, encode, verses, HEAD, ABC, json
from itertools import permutations
import subprocess
import time


def measure(rows, args):
    stream = ''.join(f'{i} {j//3} {a[j]} {a[j+1]} {a[j+2]}\n'
                     for i,a in enumerate(rows) for j in range(0,len(a)-2,3))
    out = subprocess.check_output(['generated/work_W478/interval']+args,
                                  input=stream,text=True).splitlines()
    duration = float(out.pop()) if len(args)<2 else None
    table = []
    for line in out:
        nums = list(map(int,line.split()))
        assert len(nums)==14
        table.append([nums[j:j+2] for j in range(0,14,2)])
    assert len(table)==(9 if duration is None else 10)
    return table,duration


def total(table, mode, ps, k):
    rows = table[-1:]*3 if mode=='all' else table[3*'FRI'.index(mode):][:3*'FRI'.index(mode)+3]
    return [[sum(row[6 if k==6 else k+p-5][w] for row,p in zip(rows,ps))
             for w in range(2)]][0]


def check():
    for s in verses():
        for _,order,mode in MENU:
            a = [encode(s[i*110:i*110+108],order,mode) for i in range(9)]
            tab,_ = measure(a,['alt','quick'])
            for k in (0,3,6):
                assert total(tab,mode,list(map(len,order)),k) == [0,0]
    for v in ([82]*83, list(range(83)), list(range(75,83))+list(range(22)),
              [0,29,30,44,45,82,82,82]):
        a = [[u for x in v for u in [x]*3][i:i+30] for i in range(0,3*len(v),30)]
        # Split into panels of at most ten triples and check all buckets directly.
        tab,_ = measure(a,['alt','quick'])
        for k in range(7):
            groups = {}
            for i,r in enumerate(a):
                for t,x in enumerate(r[::3]):
                    key = t if k==6 else (i if k>=3 else None,t%(5+k%3))
                    groups.setdefault(key,[]).append(x)
            for w,width in enumerate([30,45]):
                loss = sum(min(sum((x-start)%83>=width for x in g)
                               for start in range(83)) for g in groups.values())
                assert all(row[k][w]==loss for row in tab[6:])


def main():
    start = time.perf_counter()
    check()
    _,_,packet = data()
    size = sum(len(r)//3 for r in packet)
    read = json.loads((OUT/'read.json').read_text())
    tab,t1 = measure(packet,[])
    alt,t2 = measure(packet,['alt'])
    assert tab == alt
    cases = {}
    for tag,order,mode in MENU:
        actual = ''.join(t[:len(t)//3*3] for t in read[tag])
        assert len(actual)==3*size
        loss = [sum(c not in HEAD for c in actual),
                sum(not (c.isalpha() or c==' ') for c in actual)]
        bounds = [total(tab,mode,list(map(len,order)),k) for k in (0,3,6)]
        assert all(x<=y for pair in bounds for x,y in zip(pair,loss))
        cases[tag] = dict(bounds=bounds,actual=loss)
    result = {mode:[[min(total(tab,mode,p,k)[w] for p in permutations([5,6,7]))
                     for w in (0,1)] for k in [0,3,6]] for mode in ('F','R','I','all')}
    out = dict(complete=size,modes=result,fixed=cases,rows=tab,
               timings=[t1,t2,time.perf_counter()-start])
    print(size,result,out['timings'])
    (OUT/'interval.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
