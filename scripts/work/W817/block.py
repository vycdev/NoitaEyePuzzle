"""One arbitrary replacement. No restrictions on the phase change across it."""
import time
from core import *
from screen817 import packets,settings


def run(m,a,book,starts,wire,K):
    p,i=C.c_char_p,C.c_int
    dll.blocks.argtypes=[i,i,i,p,p,p,p,i,C.POINTER(i),i,i,i,C.POINTER(C.c_int64),C.POINTER(i)]
    dll.blocks.restype=None
    arr=C.c_int*len(starts)
    L=arr(*starts)
    data=[]
    for route in [0,1]:
        out=(C.c_int64*5)()
        hits=arr()
        dll.blocks(route,a,len(m.b),m.b,m.s,wire,book,len(book),L,len(starts),len(wire),K,out,hits)
        data.append((out[:],hits[:]))
    assert data[0]==data[1]
    return data[0]


def check():
    rand=rng('block')
    allcount=positive=0
    for z in range(100):
        a=3
        m=Rings(bytes(rand.sample(range(10),10)),bytes([1,2,3,0,5,6,7,8,9,4]))
        book=bytes(rand.choices(range(a),k=13))
        wire=bytes(rand.choices(range(10),k=10))
        if z%2:
            wire=m.emit(book[:10],m.draw(rand,a))
        starts=range(4)
        counts,hits=run(m,a,book,starts,wire,2)
        bound=0
        for i in starts:
            best=0
            smaller=False
            for b,v in itertools.product(range(3),repeat=2):
                if i+10-v+b>len(book):
                    continue
                for j in range(11-v):
                    t=book[i:i+j]+bytes([a])+book[i+j+b:i+10-v+b]
                    w=wire[:j]+bytes([0])+wire[j+v:]
                    status=equations(m,a+1,[t],[w])[0]
                    bound+=1
                    if status=='ok':
                        if max(b,v)==2:
                            best+=1
                        else:
                            smaller=True
            assert hits[i]==best and (not smaller or best>0)
            positive+=bool(best)
        assert counts[0]==bound
        allcount+=bound
    return allcount,positive


def plants(K):
    rand=rng(('block',K))
    for a,(book,starts,_) in books().items():
        for j in range(24):
            name,b,s=list(menu())[j%3]
            m=Rings(b,s)
            i=rand.choice(starts[:-10])
            v=rand.randrange(K+1)
            rem=rand.randrange(K+1)
            cut=rand.choice([0,64-v,rand.randrange(65-v)])
            t=book[i:i+cut]+bytes(rand.choices(range(a),k=v))+book[i+cut+rem:i+64-v+rem]
            w=physical(m,t,m.draw(rand,a))
            assert len(t)==64 and run(m,a,book,[i],w,K)[0][4]==1


def main(K):
    start=time.process_time()
    tiny=check()
    plants(K)
    print(tiny,'48 full-size controls',time.process_time()-start,flush=True)
    rows,_=common.messages()
    data={'tiny':tiny,'practice_cpu':time.process_time()-start,'packets':{}}
    t=time.process_time()
    for tag,rr,head in packets(rows):
        if tag=='eyes':
            t=time.process_time()
        start=time.process_time()
        results=[]
        for a,(book,starts,_) in books().items():
            if tag!='eyes':
                starts=starts[:1000]
            for name,f,m,wires in settings(rr,head):
                assert time.process_time()-t<(580 if tag=='eyes' else 195)
                counts=[run(m,a,book,starts,w,K)[0] for w in wires]
                results.append(dict(a=a,name=name,frame=f,counts=counts))
                if tag=='eyes':
                    print(K,a,name,f,[q[2:] for q in counts],round(time.process_time()-t,3),flush=True)
        data['packets'][tag]=dict(cpu=time.process_time()-start,rows=results)
        save('block%d.json'%K,data)


if __name__=='__main__':
    main(int(sys.argv[1]))
