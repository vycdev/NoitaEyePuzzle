"""Enumerate supersets of all two-edit alignments without filling unknowns."""
from common import *
from collections import Counter
import itertools
import random

editlib=C.CDLL(str(TMP/'edits.so'))
editlib.edits.argtypes=[I,I,V,I,V,I,V,V,I,I,V,V,C.c_double]
editlib.edits.restype=I


def scan(p,src,idx,alt,budget=1500):
    cap=65536
    buf=(I*(5*cap))();info=(C.c_uint64*2)()
    z=editlib.edits(p.n,len(p.k),src,len(src),idx.buffer_info()[0],len(idx),
                     p.k,p.y,alt,cap,buf,info,budget)
    if z<0:raise TimeoutError(z)
    return sorted(tuple(buf[j:j+5]) for j in range(0,5*z,5)),list(info)


def owner(p,s,r):
    j,a,b,g,h=r
    names={}
    for t,(key,y) in enumerate(zip(p.k,p.y)):
        if t in (a,a+1,b,b+1):continue
        pos=j+t+(0 if t<a else g if t<b else h)
        if pos>=len(s) or (t and pos<=j):return None
        slot=(key+y+(s[pos-1] if t else 0))%p.n
        if names.setdefault(slot,s[pos])!=s[pos]:return None
    return names


def controls():
    rng=random.Random(742);trials=hits=0
    for _ in range(250):
        n=rng.randrange(4,9);A=rng.randrange(2,n+1)
        t=rng.randrange(4,10)
        values=lambda m,l:bytes(rng.randrange(m) for _ in range(l))
        p=Packet(n,A,values(n,t),values(n,t),b'')
        src=values(A,t+rng.randrange(3))
        idx=array.array('i',[0])
        full=[(0,a,b,g,g+h) for a,b in itertools.combinations_with_replacement(range(t),2)
              for g,h in itertools.product(range(-1,2),repeat=2)]
        expected=[r for r in full if owner(p,src,r) is not None]
        assert expected==scan(p,src,idx,0)[0]==scan(p,src,idx,1)[0]
        trials+=len(full);hits+=len(expected)
    # Two real edits, all ordered types, including edits at the start.
    ct=0
    for st in settings():
        if st.sel!='key':continue
        src,starts,_=source(st.lang)
        st.book=''.join(rng.sample(st.book,len(st.book)))
        for g,h in itertools.product(range(-1,2),repeat=2):
            text=src[rng.choice(starts[:100]):][:66]
            a,b=sorted(rng.sample(range(64),2))
            if g==h==-1:a=0;b=1
            changed=bytearray(text)
            for k,delta in [(a,g),(b,h)]:
                if delta==1:del changed[k]
                elif delta==0:changed[k]=(changed[k]+1)%len(st.alpha)
                else:changed.insert(k,rng.randrange(len(st.alpha)))
            mapped=W.encode(st,''.join(st.alpha[x] for x in changed[:64]))
            p=packet(st,mapped)
            expected=(0,a,b,g,g+h)
            assert owner(p,text,expected) is not None
            assert expected in scan(p,text,array.array('i',[0]),0)[0]
            assert expected in scan(p,text,array.array('i',[0]),1)[0]
            ct+=1
    return dict(tiny=trials,compatible=hits,plants=ct)


def main():
    ctrl=controls()
    print(ctrl,flush=True)
    wires,_=inputs()
    rows=[];cpu=[0.,0.]
    for st in settings():
        if st.sel!='key':continue
        src,idx,_=source(st.lang)
        tabs=[];stats=[];offsets=[]
        for w in wires:
            gs=w[st.start:st.start+64]
            rec=[]
            for alt in (0,1):
                p=packet(st,gs,alt)
                begin=time.process_time()
                traces,steps=scan(p,src,idx,alt,1500-cpu[alt])
                cpu[alt]+=time.process_time()-begin
                rec.append(traces);stats.append(steps)
            assert rec[0]==rec[1]
            tabs.append([owner(p,src,r) for r in rec[0]])
            assert all(a is not None for a in tabs[-1])
            offsets.append(len({r[0] for r in rec[0]}))
        count=len(tabs[0])*len(tabs[1])
        if count>2000000:raise TimeoutError
        ok=sum(all(b.get(j,x)==x for j,x in a.items()) for a in tabs[0] for b in tabs[1])
        rows.append(dict(cell=label(st),stats=stats,local=list(map(len,tabs)),offsets=offsets,
                         joins=count,compatible=ok))
        if len(rows)%4==0:print(len(rows),cpu,rows[-1]['local'],flush=True)
    save('edits.json',dict(cpu=cpu,controls=ctrl,cells=rows))


if __name__=='__main__':main()
