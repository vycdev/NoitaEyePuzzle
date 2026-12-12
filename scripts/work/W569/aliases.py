"""One-payload subsequence necessary for each primary reading."""
import time
import json
from math import comb
from log import OUT, data, rng, tags, NAMES
from panelcheck import inputs
from subseq import run, brute


def controls(right):
    tests=[]
    ans=[]
    for i in range(600):
        r=rng('alias-tiny',i)
        s=''.join(r.choices('ABCDE',k=r.randrange(1,11)))
        v=r.choices(range(6),k=r.randrange(1,14))
        tests.append((s,v))
        ans.append(brute(s,v))
    for i in range(24):
        r=rng('alias-long',i)
        a=r.sample([x for x in range(83) if x!=66],82)
        v=[]
        for c in right:
            j=ord(c)-65
            v.append(a[j+26*int(v[-1:]==[a[j]])])
        z=v.copy()
        for j in range(1+i):
            z.insert(r.randrange(len(z)+1),a[52+j])
        v[3]=v[0]
        for x,goal in [(z,1),(v,0)]:
            assert all(p!=q for p,q in zip([66]+x,x))
            tests.append((right,x))
            ans.append(goal)
    return tests,ans


def controls_run(right):
    tests,ans=controls(right)
    assert all(a==b[0]==b[3] for a,b in zip(ans,run(tests,'generated/work_W569/subseq')))


def screen(t,d):
    result={}
    for name,v in d.items():
        start=time.monotonic()
        row,=run([(t,v)],'generated/work_W569/subseq')
        assert -1 in row or row[0]==row[3]
        result[name]=[comb(len(v),len(t)),row,time.monotonic()-start]
        print(name,len(t),result[name],flush=True)
    return result


if __name__=='__main__':
    start=time.monotonic()
    t=''.join(inputs()['right'])
    controls_run(t)
    d=dict(zip(NAMES,[b[1:] for b in data()]))
    out={'right':screen(t,d)}
    if any(z[1][0]!=0 or z[1][3]!=0 for z in out['right'].values()):
        out['short']=screen(''.join(inputs()['short']),{'E3':d['E3']})
        seq=tags(inputs()['right'])
        encoded=''.join(chr(65+sorted(set(seq)).index(c)) for c in seq)
        out['tagged']=screen(encoded,d)
    out['seconds']=time.monotonic()-start
    (OUT/'aliases.json').write_text(json.dumps(out,indent=2)+'\n')
