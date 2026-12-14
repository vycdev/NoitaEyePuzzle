"""Both bounded runs receive the same ordered list of outstanding cells."""
import json
import subprocess
from collections import Counter
from tape import OUT, GEN, save, check_deal, data, from_csv
from clocks import controls


def run():
    check_deal()
    wires=from_csv()
    assert data()==wires
    expected=[(x,y) for x,y in controls() if x[1]==0]
    prior=json.loads((OUT/'clocks.json').read_text())['rows']
    todo=[[d,t,m,h,A] for A in [27,30,37] for d,t,m,h,k,_ in prior['0,'+str(A)] if k<0]
    rows=[[len(x),*x] for x in wires]+[[len(expected)]]+[x for x,_ in expected]+[[len(todo)]]+todo
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    checks=[]
    seconds=[]
    for verify in range(2):
        print('implementation',verify,flush=True)
        r=subprocess.run([GEN/'sets',str(verify)],input=inp,capture_output=False,
                         stdout=subprocess.PIPE,text=True,check=True)
        cases=[]
        tiny=[]
        for line in r.stdout.splitlines():
            name,key,*rest=line.split()
            if name=='control':
                assert int(key)==len(tiny)
                k,n=expected[int(key)][1]
                fail,count,peak=map(int,rest)
                assert fail==-1 or (k!=-1 and fail>=k)
                if k==-1:
                    assert count>=(n or 1)
                tiny.append(rest)
            elif name=='controls':
                assert int(key)==len(tiny)==len(expected)
            elif name=='case':
                assert int(key)==len(cases)
                cases.append(list(map(int,rest)))
            else:
                assert name=='elapsed'
                seconds.append(float(key))
        if not verify:
            baseline=tiny
        else:
            assert tiny==baseline
        checks.append(cases)
        print(len(cases),seconds[-1],flush=True)
    paired=[]
    for trial,x,y in zip(todo,*checks):
        assert x==y
        paired.append(trial+x)
    print(Counter((a[4],a[5]<0) for a in paired))
    save('sets.json',dict(controls=len(expected),seconds=seconds,planned=len(todo),
                          completed=list(map(len,checks)),columns='dir,t,m,h,A,fail,terminal,peak',
                          rows=paired))


if __name__=='__main__':
    run()
