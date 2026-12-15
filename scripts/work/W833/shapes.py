"""Two exact fork shapes. Tests practice windows only."""
from model import *
sys.path.insert(0,str(HERE))
from forks import print_by_inverse
from concurrent.futures import ThreadPoolExecutor
import subprocess
import decision as D

def prepare(lang,shape,cell,key,mode,window):
    B=cell.deck[:]
    h=cell.h
    prev=B[0] if h==1 else 5
    reader='SD' if cell.rule[0]=='SD' else cell.rule[1][-2:]
    if reader!='SD':
        slot=B.index(prev)
        B[0],B[slot]=B[slot],B[0]
    table=chart(lang+mode,key)
    xs=[table[c] for c in window]
    zs=forward(xs,*matrices(key))
    gs=print_by_inverse(cell,zs)
    record=[('SD','U0','U1').index(reader),list(STOP).index(cell.stop)*2+cell.flip,
            h,len(table),shape,prev]+B+gs[:66]+zs[:66]+xs[:66]
    record+=list(table.values())+[0]*(30-len(table))
    record+=[ord(c)%82 for c in (key*6)[:6]]+list(invert(matrices(key)[0]))
    assert len(record)==327
    return bytes(record),(cell,key,xs,gs,shape)

def replay(item,example):
    cell,key,x,g,shape=item
    a,b,end=(21,27,31) if shape else (25,33,49)
    xs=x[:]
    for j,c in enumerate((a,b)):
        xs[c-cell.h:c-cell.h+4]=example[j*4:j*4+4]
    diff=set(range(a,a+4))|({28} if shape else set(range(33,37)))
    assert {i for i,(l,r) in enumerate(zip(xs,x),cell.h) if l!=r}==diff
    z=forward(xs,*matrices(key))
    assert literal(z,key)==xs
    msg=wire(cell,cell.deck,z,[cell.deck[74],66,5][:cell.h])
    assert physical(cell,cell.deck,msg)==(z,None)
    assert {i for i,(l,r) in enumerate(zip(g,msg[cell.h:]),cell.h) if i<=end and l!=r}==diff

def native(tag,raw):
    t=time.perf_counter()
    resp=subprocess.check_output([G/'shapes',tag],input=raw)
    return [list(map(int,row.split())) for row in resp.splitlines()],time.perf_counter()-t

def compare(pool,header,rows):
    raw=header+b''.join(row for row,_ in rows)
    (a,t),(b,u)=[job.result() for job in [pool.submit(native,j,raw) for j in ('A','B')]]
    assert len(a)==len(b)==len(rows)
    for x,y,(_,item) in zip(a,b,rows):
        assert x[:8]==y[:8]
        for report in (x,y):
            if sum(report[4:8]):
                assert report[8]>=0
                replay(item,report[8:])
            else: assert report[8]==-1
    return [x[:8] for x in a],np.array([t,u])

def main():
    start=time.perf_counter()
    sources=S.sources()
    header=bytes(np.array([clocks(stop)[flip][:66] for stop in STOP for flip in range(2)],'u1'))
    stats={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for shape in (1,0):
            for lang in LANGS:
                r=rng(f'template/{shape}/{lang}')
                text=sources[lang][0]
                out=[]
                dur=np.zeros(2)
                for i,cell in enumerate(CELLS):
                    cases=[]
                    for key,mode in product(KEYS,'JS'):
                        j=r.randrange(len(text)-79)
                        cases.append(prepare(lang,shape,cell,key,mode,text[j:j+80]))
                    counts,t=compare(pool,header,cases)
                    out.extend(counts)
                    dur+=t
                    if i%6==5:
                        print(lang,shape,i+1,dur,np.sum(np.array(out)[:,4:],axis=0),flush=True)
                name=lang+('E4' if shape else 'E1')
                stats[name]=dict(counts=out,wall_s=dur.tolist())
                save('shapes.json',dict(stats=stats,child_s=D.child(),**timed(start)))

if __name__=='__main__': main()
