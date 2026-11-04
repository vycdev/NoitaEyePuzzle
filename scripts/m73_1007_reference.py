"""Separate wheel/letter trial oracle, no production model or native import."""
from m73_1007_common import *
def params(key):
    bias=key%83;phase=key//83%83;mul=key//6889%82+1;keyword=key//(6889*82)
    return keyword%27,keyword//27%27,keyword//729,mul,phase,bias
def impulse(j,a,hist,coeff,carry):
    p,pp,ppp=hist;u,v,w=coeff
    if j==5:return 1+(a+w)%27
    if j==10:return 1+(a+carry)%27
    contacts=hist
    if j==1:contacts=[z*z for z in hist]
    if j==3:contacts=[p*pp,pp*ppp,ppp*p]
    if j==4:contacts=[p^pp,pp^ppp,ppp^p]
    signed=-a if j==2 and sum(hist)%2 else a
    return 1+(signed+sum(x*y for x,y in zip(coeff,contacts)))%27
def encode(j,key,text):
    u,v,w,m,q,b=params(key);out=[];wheel=[(i*i*i+b)%83 for i in range(83)]
    assert len(set(wheel))==83
    for body in text:
        at=q;orientation=1;hist=[26]*3;carry=0;row=[]
        for a in body:
            at=(at+m*orientation*impulse(j,a,hist,(u,v,w),carry))%83
            row.append(wheel[at])
            if j==5:orientation=orientation*2**(1+(u*a+v)%27)%83
            carry=sum(x*y for x,y in zip((u,v,w),hist))//27
            hist=[a]+hist[:2]
        out.append(row)
    return out
def decode(j,key,cipher):
    u,v,w,m,q,b=params(key);out=[];wheel=[(i*i*i+b)%83 for i in range(83)]
    for body in cipher:
        at=q;orientation=1;hist=[26]*3;carry=0;row=[]
        for y in body:
            positions=[(at+m*orientation*impulse(j,a,hist,(u,v,w),carry))%83 for a in range(27)]
            glyphs=[wheel[p]for p in positions]
            assert len(set(glyphs))==27
            if y not in glyphs:return None
            a=glyphs.index(y);at=positions[a];row.append(a)
            if j==5:orientation=orientation*2**(1+(u*a+v)%27)%83
            carry=sum(x*y for x,y in zip((u,v,w),hist))//27
            hist=[a]+hist[:2]
        out.append(row)
    return out
def score(text):
    import struct
    table=struct.unpack('<19683i',(G/'language.bin').read_bytes());s=0
    for row in text:
        history=[26,26]
        for a in row:s+=table[(history[0]*27+history[1])*27+a];history=[history[1],a]
    return s
def source_replay(src):
    book=(G/'books'/f'A27_{src["book"]}.txt').read_text();bodies=[[None]*n for n in L]
    for w in src['windows']:
        chars=book[w['offset']:w['offset']+w['length']]
        for k,c in enumerate(chars):
            assert bodies[w['body']][w['start']+k]in(None,c)
            bodies[w['body']][w['start']+k]=c
    assert [''.join(b)for b in bodies]==src['text']
    assert [[ALPH['A27'].index(c)for c in b]for b in src['text']]==src['plaintext']
    return 1027
