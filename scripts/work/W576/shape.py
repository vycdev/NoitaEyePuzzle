"""Directed trails conditional on opening/closing opportunities."""
from distribution import *

def role(s,end,gaps):
    eligible={v for v in set(s) if s.count(v)==2 and v!=end}
    return tuple((1 if s.index(v)==i else -1) if v in eligible else 0
                 for i,v in enumerate(s) if gaps or v in eligible)

def census(s,end,gaps,cap):
    args=[len(s),-1 if end is None else end,int(gaps),cap]+list(s)
    lines=subprocess.check_output([str(TMP/'shape')],input=' '.join(map(str,args))+'\n',text=True).splitlines()
    stop,nodes,cpu,total=lines[0].split()
    h=Counter()
    for line in lines[1:]:
        r,c,m=map(int,line.split())
        h[r,c]=m
    assert sum(quadruples(s,end))==int(total)
    if stop=='0':assert quadruples(s,end) in h
    return h,dict(stop=int(stop),nodes=int(nodes),cpu=float(cpu),mass=sum(h.values()),bins=len(h))

def verify():
    checks=trails=0
    for i in range(80):
        g=rng('shape',i)
        s=[0]
        for j in range(6+i%9):
            s.append(g.choice([v for v in range(4+i%6) if v!=s[-1]]))
        end=g.choice([None,s[0]])
        options=list(support.trails(s))
        trails+=len(options)
        for gaps in (True,False):
            want=role(s,end,gaps)
            ref=Counter(quadruples(t,end) for t in options if role(t,end,gaps)==want)
            assert census(s,end,gaps,60)[0]==ref
            checks+=1
    return dict(trails=trails,checks=checks)

def describe(h,rc):
    ans=report(h,rc)
    ans.update(best64=1-(1-ans['size'])**64,hist=support.histogram(h))
    return ans

def total_condition():
    small=json.loads((OUT/'smaller.json').read_text())
    w3=hist(json.loads((OUT/'w3_0.json').read_text()))+hist(json.loads((OUT/'w3_1.json').read_text()))
    h=conv(convolve([hist(row) for row in small]),w3)
    target=tuple(json.loads((OUT/'eye.json').read_text())['rc'])
    keep=lambda z,t:Counter({k:v for k,v in z.items() if sum(k)==sum(t)})
    a=describe(keep(h,target),target)
    b=describe(convolve([keep(hist(row),row['rc']) for row in small]+[keep(w3,(69,93))]),target)
    return dict(pooled=a,individual=b)

def main():
    start=time.monotonic()
    out=dict(verify=verify(),fixed=total_condition(),graphs=[])
    print(out['verify'],flush=True)
    x,_,runs=old.load()
    ends=[e for _,e in rows()]
    draw=old.n_sampler(x,runs)
    cpu=0
    for i in [-1]+list(range(24)):
        seq=packet(x,runs) if i<0 else draw(rng('N',i))
        rc=tuple(map(sum,zip(*(quadruples(s,e) for s,e in zip(seq,ends)))))
        case={'i':i}
        for gaps,key in ((True,'gaps'),(False,'free')):
            parts=[]
            log=[]
            for j,(s,e) in enumerate(zip(seq,ends)):
                if cpu>=1500:break
                h,z=census(s,e,gaps,min(60,1500-cpu))
                cpu+=z['cpu']
                log.append(z)
                if z['stop']:break
                if j not in (8,11):
                    rule=role(s,e,gaps)
                    assert h==Counter(quadruples(t,e) for t in support.trails(s) if role(t,e,gaps)==rule)
                parts.append(h)
            case[key]=dict(log=log)
            if len(parts)==len(seq):
                case[key].update(describe(convolve(parts),rc))
        out['graphs'].append(case)
        print(i,[(case[k].get('total'),case[k].get('bins'),case[k].get('p')) for k in ('gaps','free')],cpu,flush=True)
        if cpu>=1500:break
    out.update(cpu=cpu,seconds=time.monotonic()-start)
    save('shape',out)

if __name__=='__main__':main()
