"""Run a contiguous range of tape lengths and replay the extrema."""
import subprocess
import sys
import random
import json
from tape import (D,T,GEN,OUT,PANELS,ALPHA,Rule,save,books,physical,from_csv,data,
                  check_deal,support,failure)


def simulate(tag, prefix, ranks):
    lo,hi,step,t,first,comp,f,h,reset=tag[:9]
    d=list(D)
    if h:
        x=d.index(prefix[-1])
        d[0],d[x]=d[x],d[0]
    line=list(prefix)
    a=t
    for r in ranks:
        v=d[r]
        line.append(v)
        if first:
            d[r],d[0]=d[0],d[r]
        for _ in range(83-r if comp else r):
            i,j=T[a]
            if j or not first:
                d[i],d[j]=d[j],d[i]
            a+=step
            if a==hi: a=lo
            if a<lo: a=hi-1
        if not first:
            k=d.index(v)
            d[0],d[k]=d[k],d[0]
        if reset:
            a=t
    return line


def controls():
    rng=random.Random(700)
    prose=books()
    for i in range(64):
        lo,hi=[(77,78),(81,82),(0,9),(9,82),(0,82),(72,81),(31,39),(3,62)][i%8]
        f=rng.choice([1,3])
        tag=[lo,hi,rng.choice([-1,1]),rng.randrange(lo,hi),rng.randrange(2),
             rng.randrange(2),f,rng.randrange(2),rng.randrange(2)]
        src=prose[i//8%2]
        alpha=list(ALPHA.values())[2*(i//8%2)+(i//16%2)]
        off=rng.randrange(len(src)-90)
        z=[alpha.index(x)+1 for x in src[off:off+90]]
        if i>=32:
            z=[1,82]*3+list(range(1,38))
        line=simulate(tag,[50,66,5][:f],z)
        if i>=48:
            line=line[:f+4]+[line[f+3]]
            z=z[:4]+[0]
        yield [*tag,len(line),*line],z


def check_trace(tag,wires):
    lo,hi,step,t,first,comp,f,h,reset,m=tag
    rule=Rule(f,h,t-lo,step,comp,reset,first)
    wire=wires[m]
    z=[r for r,_,_ in physical(rule,wire,tape=T[lo:hi])]
    assert len(z)==len(wire)-f
    assert simulate(tag,wire[:f],z)==wire
    return [support(z,f),failure(z,f,27),failure(z,f,30)],z


def run(l0,l1):
    check_deal()
    wires=from_csv()
    assert data()==wires
    expected=list(controls())
    rows=[[len(x),*x] for x in wires]+[[len(expected)]]+[x for x,_ in expected]
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    primary={r['rule']:r for r in json.loads((OUT/'primary.json').read_text())['rows']}
    process=subprocess.Popen([GEN/'intervals',str(l0),str(l1)],stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE,text=True)
    process.stdin.write(inp)
    process.stdin.close()
    c,p=0,0
    survivors=[]
    report={}
    for line in process.stdout:
        name,key,*rest=line.split()
        if name=='control':
            assert int(key)==c and list(map(int,rest))==expected[c][1]
            c+=1
        elif name=='controls':
            assert int(key)==c==len(expected)
            print('controls',c,flush=True)
        elif name=='primary':
            lo,hi,step,t,first,comp,f,h,reset,m=map(int,key.split(','))
            q=Rule(f,h,t,step,comp,reset,first)
            assert primary[q.tag()]['panels'][m][5:]==list(map(int,rest))
            p+=1
        elif name=='pass':
            tag=list(map(int,key.split(',')))
            _,z=check_trace(tag,wires)
            assert len(set(z))==int(rest[0])<=37
            display={a:''.join(b[r-1] for r in z) for a,b in ALPHA.items() if max(z)<=len(b)}
            survivors.append([tag,len(set(z)),display])
            print('survivor',tag,display,flush=True)
        elif name=='elapsed':
            secs=float(key)
        elif name=='maxima':
            for j in range(3):
                tag=list(map(int,rest[2*j+1].split(',')))
                result,_=check_trace(tag,wires)
                assert result[j]==int(rest[2*j])
            report[key][name]=rest
        elif name=='counts':
            report[key]={name:list(map(int,rest))}
        else:
            assert name in ('support','en','fi')
            hist={int(a):int(b) for a,b in (x.split(':') for x in rest)}
            assert sum(hist.values())==report[key]['counts'][0]
            report[key][name]=hist
    assert process.wait()==0 and len(report)==18 and p==1152*(l1==82)
    expected_n=sum(n*(83-n) for n in range(l0,l1+1))*32
    assert all(v['counts'][0]==expected_n for v in report.values())
    brief=dict(lengths=[l0,l1],controls=c,embedded=p,seconds=secs,
               witnesses='lo,hi,step,origin,holdFirst,complement,frame,preload,restart,panelIndex',
               counts='paths,zero,survivors,decisions',
               maxima='38th,tag,first>27,tag,first>30,tag',
               survivors=survivors,by_frame_panel=report)
    save('intervals_%d_%d.json'%(l0,l1),brief)
    print('seconds',secs,'panels',expected_n*18,'survivors',len(survivors),'embedded',p)


if __name__=='__main__':
    run(*map(int,sys.argv[1:]))
