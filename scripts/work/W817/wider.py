"""Follow-up 1. Local empty-prefix boundaries and independent cycle counts."""
import time
from core import *
from screen817 import packets,settings,filter_list


def tests():
    m=Rings(bytes(range(10)),bytes([1,2,3,0,5,6,7,8,9,4]))
    ts=(bytes([0,0,0]),bytes([1,1,0,1]))
    ws=(bytes([0,1,2]),bytes([4,5,2,8]))
    assert joint(m,2,ts,ws)==4
    assert all(joint(m,2,ts,ws,j)==0 for j in [0,4])
    rand=rng('independent')
    missed=0
    for i in range(120):
        name,b,s=next(menu())
        m=Rings(b,s)
        a=27
        # Both parities for the non-coprime pair of cycles.
        vals=[rand.sample(range(83),a) for _ in m.c]
        R=rand.sample(m.c[0],20)+m.c[1]+m.c[2]
        t=bytes(rand.choices(range(a),k=64))
        w=bytes(m.emit(t,(R,vals[m.pos[b[R[x]]][0]]))[j] for j,x in enumerate(t))
        for route in [0,1]:
            for c in m.c:
                assert local(route,m,a,w,t,[0],64,c[0])==[0]
        missed+=bool(joint(m,a,[t,b''],[w,b'']))
    assert missed
    return missed


def boundary(m,a,w,book,starts,low):
    def check(n,offsets):
        return filter_list(m,a,w,book,offsets,n)[0]
    active=check(low,starts)
    assert active
    high=64
    while low+1<high:
        n=(low+high)//2
        test=check(n,active)
        if test:
            low,active=n,test
        else:
            high=n
    assert active==check(low,starts)
    failed,report=filter_list(m,a,w,book,starts,high)
    assert not failed
    return dict(max=low,multiplicity=len(active),first_empty=report)


def restricted(m,a,w,book,starts,n):
    # A and B use opposite cycle labellings. Use a representative slot.
    targets=[c[0] for c in m.c if len(c)>1] if math.prod(m.sizes)!=m.order else [-1]
    out=[]
    for route in [0,1]:
        active=starts
        for target in targets[::1-2*route]:
            z=local(route,m,a,w,book,active,n,target)
            active=[off for off,code in zip(active,z) if code==0]
        out.append(active)
    assert out[0]==out[1]
    return out[0]


def run():
    t=time.process_time()
    missed=tests()
    rows,_=common.messages()
    print('independent cases rejected if shared',missed,flush=True)
    data={'conflicts':missed,'setup':time.process_time()-t,'packets':{}}
    start=time.process_time()
    for tag,rr,head in packets(rows):
        if tag=='eyes':
            start=time.process_time()
        t=time.process_time()
        results=[]
        for a,(book,starts,_) in books().items():
            bare=book.replace(bytes([a-1]),b'')
            for name,f,m,wires in settings(rr,head):
                assert time.process_time()-start<(1260 if tag=='eyes' else 460)
                row=dict(a=a,name=name,frame=f)
                if tag=='eyes':
                    row['original']=[boundary(m,a,w,book,starts,n) for w,n in zip(wires,[24,20])]
                    lists=[filter_list(m,a,w,book,starts,40)[0] for w in wires]
                    row['joint40']=joins(m,a,book,tuple(w[:40] for w in wires),lists,40)
                for key,source in [('spaces',book),('bare',bare)]:
                    init=range(len(source)-63)
                    if tag!='eyes':
                        init=init[:1000]
                    steps=[[len(init),len(init)]]
                    offsets=[init,init]
                    for tier in [(24,20),(40,40),(64,64)]:
                        offsets=[restricted(m,a,w,source,L,n) for L,w,n in zip(offsets,wires,tier)]
                        steps.append(list(map(len,offsets)))
                    row[key]=steps
                results.append(row)
                if tag=='eyes':
                    print(a,name,f,[z['max'] for z in row['original']],row['spaces'][-2:],row['bare'][-2:],flush=True)
        data['packets'][tag]=dict(cpu=time.process_time()-t,rows=results)
        save('wide.json',data)
    print('eye CPU',time.process_time()-start,flush=True)


if __name__=='__main__':
    run()
