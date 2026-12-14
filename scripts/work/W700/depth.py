"""Reconcile bounded reset results without reconstructing any timing assignment."""
import itertools
import json
import subprocess
from collections import Counter
from tape import OUT, GEN, save, check_deal, data, from_csv
from reset import cases


def run():
    check_deal()
    wires=from_csv()
    assert data()==wires
    expected=list(cases())
    prior=json.loads((OUT/'reset.json').read_text())
    old={tuple(x[:6]):x[6::3] for x in prior['rows']}
    todo=list(itertools.product((1,-1),(0,1),range(82),range(3,9),(0,1),(27,30)))
    todo.sort(key=lambda t:0 if 0 in old.get(t,[]) else 1)
    rows=[[len(x),*x] for x in wires]+[[len(expected)]]+[x for x,_ in expected]+[[len(todo)]]+todo
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    task=subprocess.run([GEN/'depth'],input=inp,text=True,stdout=subprocess.PIPE,check=True)
    c=capped=joint=confirmed=0
    results=[]
    for line in task.stdout.splitlines():
        name,key,*rest=line.split()
        if name=='control':
            assert int(key)==c
            v=int(rest[0])
            if v<0:
                assert c>=4608
                capped+=1
            else:
                assert v==expected[c][1]
            c+=1
        elif name=='controls':
            assert int(key)==c==len(expected)
        elif name=='case':
            assert int(key)==len(results)
            tag=todo[int(key)]
            outcomes=list(map(int,rest))
            for x,y in zip(old.get(tag,[]),outcomes[::2]):
                if min(x,y)>=0:
                    assert x==y
                    joint+=1
                    confirmed+=x==0
            results.append([*tag,*outcomes])
        else:
            assert name=='elapsed'
            secs=float(key)
    print(c,capped,joint,confirmed,len(results),secs)
    print(Counter((z[1],z[5],z[6],z[8] if len(z)>8 else None) for z in results))
    save('depth.json',dict(controls=c,capped_controls=capped,joint_decisions=joint,
                           confirmed=confirmed,seconds=secs,
                           columns='dir first t m h A status12 expanded [status16 expanded]',rows=results))


if __name__=='__main__':
    run()
