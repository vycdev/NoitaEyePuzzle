"""One fixed cyclic displacement between openings, ordinal choices unchanged."""
from common import *
from assign import Limit
from complete import decide
from capacity import certificate
from collections import Counter
import itertools
import random

native=C.CDLL(str(TMP/'rotate.so'))
native.rigid.argtypes=[V,V,I,V,I,I,V,V,V,I,I,V,C.c_double]
native.rigid.restype=I


def paired(src,idx,ps,mode,limit):
    p,q=ps
    left,right=idx
    if not len(left) or not len(right):return []
    cap=min(2000000,len(left)*len(right)*82)
    buf=(I*(3*cap))()
    n=native.rigid(src,left.buffer_info()[0],len(left),right.buffer_info()[0],len(right),
                   p.A,p.k,p.y,q.y,mode,cap,buf,limit.deadline-time.process_time())
    if n<0:raise TimeoutError(n)
    return sorted(zip(buf[:n*3:3],buf[1:n*3:3],buf[2:n*3:3]))


def shift(p,d):
    return p._replace(k=bytes((z+d)%82 for z in p.k))


def resolve(st,src,ij,ps,gs,d,limit):
    i,j=ij;results=[]
    for a,b in [(24,20),(40,40),(64,64)]:
        if a>24:limit.visit(True)
        p=ps[0].head(a).pair(shift(ps[1].head(b),d))
        s=src[i:i+a]+src[j:j+b]
        status,book=decide(p,s,limit)
        if status==3:
            proof=certificate(p,s)
            results.append([status,proof])
            break
        results.append([status,None])
        if status!=4:break
        forward(st,book,s[:a],gs[0][:a])
        forward(st,book[d:]+book[:d],s[a:],gs[1][:b])
    return results


def controls():
    rng=random.Random(742);plants=0
    for st in settings():
        if st.word not in WORDS[:2]:continue
        src,starts,_=source(st.lang)
        st.book=''.join(rng.sample(st.book,len(st.book)))
        i,j=rng.sample(range(800),2);i,j=starts[i],starts[j]
        d=rng.randrange(1,82)
        l=W.encode(st,''.join(st.alpha[x] for x in src[i:i+64]))
        st.book=st.book[d:]+st.book[:d]
        r=W.encode(st,''.join(st.alpha[x] for x in src[j:j+64]))
        ps=[packet(st,g) for g in (l,r)]
        idx=[array.array('i',[p]) for p in (i,j)]
        limit=Limit()
        alt=paired(src,idx,ps,1,limit)
        assert alt==paired(src,idx,ps,0,limit) and (d,i,j) in alt
        # Compare every displacement with literal event ownership.
        keep=[]
        for h in range(82):
            names={}
            for x,a,b,q in ps[0].head(24).pair(shift(ps[1].head(20),h)).events(src[i:i+24]+src[j:j+20]):
                if names.setdefault(b,x)!=x:break
            else:keep.append((h,i,j))
        assert alt==keep
        assert [x[0] for x in resolve(st,src,(i,j),ps,(l,r),d,limit)]==[4]*3
        plants+=1
    return plants


def main():
    before=time.process_time()
    count=controls()
    print('plants',count,flush=True)
    wires,_=inputs()
    primary=json.loads((OUT/'primary.json').read_text())
    rows=[]
    for st,r in zip(settings(),primary['cells']):
        limit=Limit(before+1500)
        src,starts,_=source(st.lang)
        gs=[w[st.start:st.start+64] for w in wires]
        ps=[packet(st,g,True) for g in gs]
        indices=[]
        for p,t,local in zip(ps,(24,20),r['local']):
            code,bad,_=screen(p.head(t),src,starts,True,remaining=limit.deadline-time.process_time())
            assert digest(code+bad)==local['receipt']
            indices.append(array.array('i',(i for i,z in zip(starts,code) if z==3)))
        pairs=paired(src,indices,ps,0,limit)
        assert pairs==paired(src,indices,ps,1,limit)
        assert sum(d==0 for d,i,j in pairs)==r['tiers'][0]['outcomes'][1]
        limit.joins=len(pairs)
        counts=[0]*4;records=[]
        for d,items in itertools.groupby(pairs,key=lambda v:v[0]):
            group=list(items)
            p=ps[0].head(24).pair(shift(ps[1].head(20),d))
            raw=b''.join(src[i:i+24]+src[j:j+20] for _,i,j in group)
            idx=array.array('i',range(0,len(raw),44))
            code,_,_=screen(p,raw,idx,remaining=limit.deadline-time.process_time())
            assert code==screen(p,raw,idx,True,remaining=limit.deadline-time.process_time())[0]
            assert 0 not in code
            for z in range(4):counts[z]+=code.count(z)
            if d==0:assert code.count(1)==len(code)
            for (_,i,j),v in zip(group,code):
                if v!=3:continue
                results=resolve(st,src,(i,j),ps,gs,d,limit)
                records.append([d,i,j,results])
        if records:print(label(st),len(records),limit.nodes,flush=True)
        rows.append(dict(cell=label(st),stages=counts,survivors=records,joins=limit.joins,
                         equal=sum(i==j for d,i,j in pairs),nodes=limit.nodes))
        if len(rows)%16==0:print(len(rows),round(time.process_time()-before,3),flush=True)
    save('rotate.json',dict(cpu=time.process_time()-before,plants=count,cells=rows))


if __name__=='__main__':main()
