"""All phases and all affine rank scales. Only tests supplied excerpts."""
import random
from itertools import product
from common import *
from free import joint
from collections import Counter

test=C.CDLL(str(TMP/'affine.so'))
test.phase.argtypes=[I,I,I,V,V,I,V,V,I,I,V,I,C.c_double]
test.phase.restype=I


def scan(n,A,src,starts,k,y,u,alt,budget=1500):
    out=(I*min(len(starts),65536))()
    h=test.phase(n,A,len(k),src,starts.buffer_info()[0],len(starts),k,y,u,alt,out,len(out),budget)
    if h<0:raise TimeoutError(h)
    return list(out[:h])


def mapping(n,s,k,y,u,h=0):
    names={}
    for i in range(1,len(k)):
        b=(k[i]+y[i]+s[i-1]*u+h)%n
        if names.setdefault(b,s[i])!=s[i]:return None
    return names


def phases():
    groups={}
    for word in WORDS:
        keys=W.keyvec(word)
        for a in range(len(keys)):
            seq=bytes(keys[(i+a)%len(keys)] for i in range(64))
            cls=bytes((v-seq[1])%82 for v in seq[1:])
            groups.setdefault(cls,[]).append((word,a,seq))
    return groups


def controls():
    ct=0
    for n,A in [(4,2),(5,3)]:
        src=b''.join(map(bytes,product(range(A),repeat=5)))
        idx=array.array('i',range(0,len(src),5))
        k=bytes(i%n for i in range(5))
        for v in range(n):
            y=bytes((v*i+i*i)%n for i in range(5))
            for u in range(n):
                left=scan(n,A,src,idx,k,y,u,0)
                assert left==scan(n,A,src,idx,k,y,u,1)
                for h in range(n):
                    assert left==[j for j in idx if mapping(n,src[j:j+5],k,y,u,h) is not None]
                    ct+=len(idx)
    rng=random.Random(742)
    plants=0
    for st in settings():
        if st.sel!='key':continue
        src,starts,_=source(st.lang)
        idx=array.array('i',rng.sample(list(starts[:400]),2))
        u,h=rng.randrange(82),rng.randrange(82)
        b=list(st.book);rng.shuffle(b)
        w=W.keyvec(st.word)
        phase=rng.randrange(1,len(w))
        k=bytes(w[(i+phase)%len(w)] for i in range(64))
        for j in idx:
            s=src[j:j+64]
            y=[]
            prev=st.initial_prev()
            glyph=[]
            for i,x in enumerate(s):
                a=(k[i]+(u*s[i-1]+h if i else rng.randrange(82)))%82
                copies=[v for v in range(82) if b[(a+v)%82]==st.alpha[x]]
                y.append(rng.choice(copies))
                prev=[c for c in st.B if c!=prev][y[-1]]
                glyph.append(prev)
            assert packet(st,glyph).y==bytes(y)
            assert all(st.alpha[x]==b[m] for m,x in mapping(82,s,k,y,u,h).items())
            for mode in (0,1):
                assert j in scan(82,len(st.alpha),src,idx,k,bytes(y),u,mode)
            plants+=1
    return dict(tiny=ct,plants=plants)


def main():
    ctrl=controls()
    print(ctrl,flush=True)
    groups=phases()
    wires,_=inputs()
    cpu=[0.,0.]
    rows=[]
    for st in settings():
        if st.sel!='key' or st.word!=WORDS[0]:continue
        A=len(st.alpha)
        src,idx,_=source(st.lang)
        gs=[w[st.start:st.start+64] for w in wires]
        ys=[[packet(st,g,mode).y for g in gs] for mode in (0,1)]
        assert ys[0]==ys[1]
        for cls,aliases in groups.items():
            w,shift,k=aliases[0]
            key=bytes(ord(w[(shift+t)%len(w)])%82 for t in range(64))
            assert k==key
            row=dict(deck=st.deck,frame=st.start,lang=W.LANGS[st.lang],word=w,phase=shift,
                     e1_windows=len(idx)*82,e4_windows=0,local=[0,0],both=0,hits=0)
            for u in range(82):
                tables=[]
                for j in (0,1):
                    if j:row['e4_windows']+=len(idx)
                    ans=[]
                    for mode in (0,1):
                        then=time.process_time()
                        ans.append(scan(82,A,src,idx,k if mode else b'\0'+cls,ys[mode][j],u,mode,1500-cpu[mode]))
                        cpu[mode]+=time.process_time()-then
                    assert ans[0]==ans[1]
                    row['local'][j]+=len(ans[0])
                    tab={}
                    for pos in ans[0]:
                        names=mapping(82,src[pos:pos+64],k,ys[0][j],u)
                        assert names is not None
                        tab[pos]=names,set(names.values())
                    if not tab:break
                    tables.append(tab)
                if len(tables)==2:
                    row['both']+=1
                    h,ij=joint(*tables,82-A,Counter())
                    row['hits']+=h
            rows.append(row)
        print(st.deck,st.start,st.lang,cpu,sum(r['local'][0] for r in rows),flush=True)
    save('affine.json',dict(cpu=cpu,controls=ctrl,groups=len(groups),
              aliases=[[(w,a) for w,a,k in g] for g in groups.values() if len(g)>1],cells=rows))


if __name__=='__main__':main()
