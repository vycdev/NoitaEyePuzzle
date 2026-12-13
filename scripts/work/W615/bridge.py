"""Cross-pivot tests with all untested slots erased."""
from collections import Counter
import itertools as it,json,time,subprocess
import crib as c
from replay import controls,raw
from omit import Relax


def run(x,ts,letters,cmd):
    start=time.monotonic()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for y in x:
            proc.stdin.write(' '.join(map(str,[len(y)]+y))+'\n')
        def ask(sub,allcases):
            pats=[''.join(v for v in t if v in sub) for t in ts]
            proc.stdin.write(' '.join([str(int(allcases))]+pats)+'\n')
            proc.stdin.flush()
            ans=proc.stdout.readline().strip()
            assert ans and (not allcases or len(ans)==216)
            if time.monotonic()-start>600: raise TimeoutError
            return ans
        full=ask(letters,True)
        out=dict(full=full)
        print(cmd[-1],Counter(full),flush=True)
        if '1' not in full:
            results={}
            for n in range(1,len(letters)+1):
                bad=[]
                for sub in it.combinations(letters,n):
                    k=''.join(sub)
                    results[k]=ask(sub,False)
                    if '1' not in results[k]:bad.append(k)
                if bad: break
            out.update(shortest=bad,first=results)
        proc.stdin.close()
    return out,time.monotonic()-start


if __name__=='__main__':
    rows,a,bs=controls(0,'E',raw())
    labels=sorted(set(a)&set(bs[0]))
    ts=[''.join(v for v in list(dict.fromkeys(a))+list(b) if v in labels) for b in bs]
    assert len(labels)==9 and list(map(len,ts))==[29,29,28]
    # The same two engines were brute-force checked on short instances in I/K.
    cmd=['generated/work_W615/bridge']
    x=c.eyes()
    out,t=run(x,ts,labels,cmd)
    check,u=run(x,ts,labels,cmd+['other'])
    assert out==check
    if '1' in out['full']:
        i=out['full'].index('1')
        k,l=list(it.permutations(rows,2))[i//3]
        y=rows[k]+rows[l]
        w=Relax(y).solve(ts[i%3])
        assert w
        out.update(example=[k,l,i%3,w])
    out.update(solvers=[t,u])
    print(out.get('shortest'),out.get('example'),t,u)
    (c.OUT/'bridge.json').write_text(json.dumps(out,indent=1)+'\n')
