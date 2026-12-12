"""Permutations preserve distinct pair counts. Verify deterministic dictionary bounds."""
from collections import Counter
import itertools
from native import compile_helper
import subprocess
import time
import trial
import audit
import verse


def tiny():
    pools=[set(x) for r in range(4) for x in itertools.combinations(range(3),r)]
    n=0
    for a,b,h,x,y in itertools.product(pools,repeat=5):
        e=len(x-a)+len(y-b)
        bound=len(h)+min(len(x),len(a-h))+min(len(y),len(b-h))
        assert len(x|y)<=bound+e
        n+=1
    return n


def main():
    start=time.perf_counter()
    target = compile_helper('diversity')
    inputs=[r[2+cut:] for cut in (0,24) for r in audit.carriers()]
    caps=[len(set(verse.blocks(r))) for r in inputs]
    observed=[len({x for t in inputs[j:j+9] for x in verse.blocks(t)}) for j in (0,9)]
    assert observed==[432,375]
    data=[' '.join(map(str,map(len,inputs))),' '.join(map(str,caps))]
    source=[]
    for i in range(2):
        for runes in zip(*verse.verse(i)):
            freq=Counter()
            for rune in runes:
                v=[trial.ABC.index(c) for c in rune]
                data.append(' '.join(map(str,[len(v)]+v)))
                freq.update(83*a+b for a,b in zip(v,v[1:]))
            source.append(freq)
    result=dict(tiny=tiny(),caps=caps,observed=observed,groups={})
    with subprocess.Popen([str(target)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        proc.stdin.write('\n'.join(data)+'\n')
        proc.stdin.close()
        result['curve_checks']=int(proc.stdout.readline())
        for line in proc.stdout:
            mask,cut,capped,bound,k,*outside=map(int,line.split())
            assert k+sum(min(a,b) if capped else a for a,b in zip(outside,caps[cut:]))==bound
            group=result['groups'].setdefault(mask,{})
            freq=sum((cnt for i,cnt in enumerate(source) if mask>>i&1),Counter())
            ordered=sorted(freq,key=lambda x:(-freq[x],x))
            record=dict(upper=bound,size=k,outside=outside,selected=ordered[:k],
                        loss=max(0,observed[cut//9]-bound))
            group[str(cut//9)+'_'+str(capped)]=record
            if capped:
                print(mask,cut,bound,k,record['loss'],flush=True)
    assert proc.returncode==0 and len(result['groups'])==12
    assert all(len(group)==4 for group in result['groups'].values())
    result['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'diversity.json',result)
    print(result['seconds'])


if __name__=='__main__':
    main()
