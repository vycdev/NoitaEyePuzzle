"""Generate and validate the complete common-sampler order census, or extract one table."""
from fractions import Fraction as F
import subprocess
import sys
import json
from model import S,P,M,OUT,Budget,base,save,sha
from census import BIN
from prescribed import TABLE,measure
from deal_domain import domain,convert,Nodes
from coverage import Occurrences
from shared_witness import verify as physical

CONFIGS=[(30,'top'),(31,'top'),(31,'reflected')]


def stages(second):
    b=Nodes()
    poly=domain(S)
    source=json.loads((OUT/('counts.json' if second else 'dates.json')).read_text())
    if not second:
        xs=Occurrences([TABLE*pow(M,-i,P)%P for i in range(25000)]).index
    else:
        xs=[]
        x=TABLE
        for i in range(25000):
            q,r=divmod(82*x,P)
            xs.append((x,P-r,1<<q))
            x=(x+(-x*5790%16807)*P)//16807
    out=[]
    for i,(k,h) in enumerate(CONFIGS):
        good=[]
        check=measure(poly,xs,k,h,1,b,second,good)
        assert json.loads(json.dumps(check)) in source['results']
        for shape,l,r in good:
            pts=convert([(a,b*P) for a,b in shape])
            assert all(d<=P for x,y,d in pts)
            out.append('%d %d %d %d '%(i,l+30,r+30,len(pts))+
                       ' '.join('%d %d %d'%w for w in pts))
    return str(len(out))+'\n'+'\n'.join(out)+'\n'


def sample(lines):
    assert lines and lines[0].startswith('sample')
    _,number,i,d,seed=lines[0].split()
    k,h=CONFIGS[int(i)]
    vertices=[]
    ranks=[]
    lengths=[]
    for line in lines[1:]:
        key,x,y,z=line.split()
        if key=='pt':
            vertices.append((F(int(x),int(z)),F(int(y),P*int(z))))
        else:
            assert key=='row'
            ranks.append(bytes.fromhex(z))
            lengths.append(int(y))
    pt=base.center(vertices)
    result=physical(pt,k,h,int(d)-30)
    assert result['lengths']==lengths and result['seed']==int(seed)
    assert result['rank_sha256']==sha(b''.join(ranks))
    return dict(word=int(number),setting=int(i),**result)


def run():
    b=Budget()
    payload=stages(False)+stages(True)
    def command(*args):
        return subprocess.run([BIN/'shared_orders',*map(str,args)],input=payload,
                              text=True,check=True,capture_output=True).stdout.splitlines()
    if len(sys.argv)>1:
        print(json.dumps(sample(command(*sys.argv[1:])),indent=1))
        return
    lines=command()
    data=[]
    for line in lines:
        print(line,flush=True)
        typ,*row=line.split()
        if typ=='counts':
            data.append(list(map(int,row)))
        if typ=='distances':
            i,n,l,h=map(int,row)
            assert h-l+1==n and (l,h)==[(9625,9898),(9883,10336),(10205,10826)][i]
        if typ=='stats':
            stats=row
    save('shared_orders',dict(settings=CONFIGS,columns=['id','R_only','routes','ranked','with_perm','with_deck'],
         counts=data,stats=stats,time=b.report()))


if __name__=='__main__':
    run()
