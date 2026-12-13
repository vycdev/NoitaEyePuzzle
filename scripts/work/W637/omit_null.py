"""Upper tail of the maximum across arbitrary deletions with both stems held."""
from omit import verify
from replay import tokens,source,OUT,prefix
from screen import base,rng
from condition import fixed
from collections import defaultdict,Counter
import json,time,resource,subprocess,sys
from pathlib import Path

def draw(arm,i,x,free,w):
    r=rng(arm,i)
    if not i:return w,x
    if arm=='deletionText':
        def mix(word):return word if word.startswith('SILM') else ''.join(r.sample(word,len(word)))
        assert len(set(sum(w,[])))==12
        return [[mix(word) for word in group] for group in w],x
    y=[]
    for row,idx in zip(x,free):
        z=row[:]
        while True:
            sample=r.sample([row[j] for j in idx],len(idx))
            for j,a in zip(idx,sample):z[j]=a
            if all(a!=b for a,b in zip([66]+z,z)):break
        assert sorted(z)==sorted(row)
        y.append(z)
    return w,y

def starts(x):
    index=defaultdict(list)
    for p,row in enumerate(x):
        for j in range(len(row)-3):
            t=tuple(row[j:j+4])
            if len(set(t))==4:index[t].append((p,j))
    return [(p,i,q,j) for g in index.values() for p,i in g for q,j in g if p!=q]

def test(solver,w,x,threshold):
    anchors=starts(x)
    arms=[];tested=0
    for m in (1,0):
        a,b=[tokens(z,m) for z in w]
        assert a[12:16]==b[:4] and len(set(b[:4]))==4
        letters={}
        def code(seq):return [letters.setdefault(c,len(letters)+1) for c in seq]
        code(b[:4])
        t=[code(a[:12][::-1]),code(a[16:]),code(b[4:])]
        n=len(letters)
        assert n<30
        for p,i,q,j in anchors:
            letters={};code(x[p][i:i+4])
            z=[code(x[p][:i][::-1][:12]),code(x[p][i+4:i+23]),code(x[q][j+4:j+43])]
            # Count the four stem signs once in each panel. Each additional
            # distinct sign occupies one type. Repeats use the remaining slots.
            if 8+sum(map(len,z))-len(set(sum(z,[]))|{1,2,3,4})+n<threshold:continue
            if 8+sum(map(len,z))<threshold:continue
            arms.append((m,p,i,q,j,a,b,n,t,z))
    for m,p,i,q,j,a,b,n,t,z in arms:
        tested+=1
        data=[0,n,2,threshold-1]
        for s,u in zip(t,z):data+=[len(s)]+s+[len(u)]+u
        solver.stdin.write(' '.join(map(str,data))+'\n')
        solver.stdin.flush()
        result=solver.stdout.readline()
        if not result:raise RuntimeError('solver stopped')
        best,_,_,_,*tail=map(int,result.split())
        if best<threshold:continue
        path=[]
        for _ in range(3):
            path.append(tail[1:tail[0]+1]);tail=tail[tail[0]+1:]
        assert verify(t,z,path)==best and not tail
        l,r,h=path
        ids=sorted(11-u for u in l)+list(range(12,16))+[v+16 for v in r]
        js=list(range(4))+[v+4 for v in h]
        plain=[a[v] for v in ids]+[b[v] for v in js]
        wire=x[p][i-len(l):i+4+len(r)]+x[q][j:j+4+len(h)]
        assert prefix(plain,wire)==len(wire)==best
        assert sum(b[v] in {a[u] for u in ids if not 12<=u<18} for v in js if v>=6)>=2
        return [1,len(anchors),tested]
    return [0,len(anchors),tested]

def run(arm,check):
    start=time.monotonic()
    exe=Path('generated/work_W637')/('omit' if check else 'verify_omit')
    cap=600 if check else 1800
    def limit():resource.setrlimit(resource.RLIMIT_CPU,(cap,cap))
    proc=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,preexec_fn=limit)
    x=base.eyes();w=source();free=fixed([],x)
    assert test(proc,w,x,32)[0] and not test(proc,w,x,33)[0]
    values=[]
    for i in range(1,25 if check else 1000):
        y,z=draw(arm,i,x,free,w)
        values.append(test(proc,y,z,32))
        if i%100==0:print(arm,i,time.monotonic()-start,flush=True)
    proc.stdin.close();assert proc.wait()==0
    out=dict(arm=arm,check=check,exceed=sum(r[0] for r in values),
             anchors=[min(r[1] for r in values),max(r[1] for r in values)],
             tested=sum(r[2] for r in values),seconds=time.monotonic()-start)
    print(out)
    out['values']=values
    (OUT/(arm+('_check' if check else '')+'.json')).write_text(json.dumps(out)+'\n')

if __name__=='__main__':run(sys.argv[1],len(sys.argv)>2)
