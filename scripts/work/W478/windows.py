"""All independently placed windows, with optional punctuation exceptions."""
from itertools import product
import json
import subprocess
import time
from trial import OUT, MENU, M, data, encode, verses
from verify import rng


def format_case(n,p,b,rows,do_pairs=0):
    return f'{n} {p} {b} {len(rows)} {do_pairs}\n'+''.join(
        str(len(r))+' '+ ' '.join(f'{u} {v}' for u,v in r)+'\n' for r in rows)


def bins(packet,words,mode,shared):
    alphabet={}
    rows=[]
    for r in packet:
        row=[]
        for i in range(3,len(r),3):
            block=r[i:i+3]
            for j,m in enumerate(M[len(block),mode][1]):
                phase=i//3%len(words[j])
                name=words[j][phase] if shared else (j,phase)
                key=alphabet.setdefault(name,len(alphabet))
                row.append((key,sum(x*y for x,y in zip(m,block))%83))
        rows.append(row)
    return rows,len(alphabet)


def run(cases):
    out=subprocess.check_output(['generated/work_W478/windows'],input=''.join(cases),text=True)
    records=[list(map(int,s.split())) for s in out.splitlines()]
    assert len(records)==len(cases)
    return records


def controls():
    cases=[]
    expect=[]
    for i in range(60):
        rand=rng('arc',i)
        n=7
        p=1+i%6
        rows=[[(rand.randrange(3),rand.randrange(n)) for _ in range(rand.randrange(5,14))] for j in range(5)]
        cases.append(format_case(n,p,3,rows))
        best=[0]*3
        for shifts in product(range(n),repeat=3):
            longest=[]
            for row in rows:
                a=m=0
                for b,x in row:
                    a=a+1 if (x-shifts[b])%n<p else 0
                    m=max(m,a)
                longest.append(m)
            best=[max(x,y) for x,y in zip(best,sorted(longest,reverse=True))]
        expect.append(best)
    for book in verses():
        for _,words,mode in MENU:
            pkt=[encode(book[i:i+101],words,mode) for i in range(0,900,100)]
            for shared in (False,True):
                rows,k=bins(pkt,words,mode,shared)
                cases.append(format_case(83,30,k,rows))
                expect.append([98]*3)
    assert run(cases)==expect
    return len(cases)


def main():
    start=time.perf_counter()
    ctrl=controls()
    _,_,pkt=data()
    names=[]
    cases=[]
    for shared,p in product((False,True),(30,45)):
        for tag,words,mode in MENU:
            rows,k=bins(pkt,words,mode,shared)
            assert k==(13 if shared else 18)
            names.append(('letters' if shared else 'positions')+str(p)+'_'+tag)
            cases.append(format_case(83,p,k,rows,1))
    records=dict(zip(names,run(cases)))
    for name in names:
        if name.startswith('letters'):
            other=records[name.replace('letters','positions')]
            assert all(x<=y for x,y in zip(records[name][:3],other[:3]))
            assert all(x>=y for x,y in zip(records[name][3:],other[3:]))
    for prefix in ('positions30','positions45','letters30','letters45'):
        rows=[v for k,v in records.items() if k.startswith(prefix)]
        print(prefix,[max(col) if j<3 else min(col) for j,col in enumerate(zip(*rows))])
    (OUT/'windows.json').write_text(json.dumps(dict(records=records,controls=ctrl,
        seconds=time.perf_counter()-start),indent=1)+'\n')


if __name__=='__main__':
    main()
