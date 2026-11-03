"""Fully paid finite Noita table keys; no game routine is run or emulated."""
from m70_990_common import *
import functools, itertools, struct
from engrt949_model import order
from lfnm984_physical import replay as cl_physical

@functools.lru_cache(None)
def cl_pull(a,v,A):
    bank=list(range(0,3*A,3));other=[i for i in range(83)if i not in bank];T=list(range(83))
    for group in [bank,other]:
        n=len(group);route=sorted(range(n),key=lambda r:((r+a+3*v)%5,(r+2*v+a//3)%n))
        for i in range(n):T[group[route[i]]]=group[route[(i+1+a%3)%n]]
    return tuple(T[(i+1)%83]for i in range(83))

def tables(key,mechanism,A):
    label=key['label'];payload=label.encode('utf8')
    # SHA-256 is a disclosed experiment recipe, NOT an identified Noita routine.
    deck=sorted(range(83),key=lambda y:(hashlib.sha256(b'M70-native-deck\0'+payload+b'\0'+bytes([y])).digest(),y))
    q=[deck.index(y)for y in range(83)]
    if mechanism=='CL':
        letters=[abc(A).index(c)for c in label.lower()if c in abc(A)]
        assert letters;w=(letters*4)[:4];pulls=[cl_pull(a,w[a%4],A)for a in range(A)]
    else:
        w=[v%13 for v in hashlib.sha256(b'M70-native-action\0'+payload).digest()[:6]]
        bank=[83*a//A for a in range(A)];supports=[bank[:14],[p for p in range(83)if p not in bank][:13]];pulls=[]
        for a in range(A):
            trans=list(range(83))
            for support in supports:
                ranks=order('B3',len(support),a,w)
                for i in [0,2,4]:
                    x,y=support[ranks[i]],support[ranks[i+1]];trans[x],trans[y]=trans[y],trans[x]
            pulls.append(tuple((p+1)%83 for p in trans))
    return w,q,pulls

def codec(key,mechanism,A,packet,decode=False):
    w,q,pulls=tables(key,mechanism,A);bank=list(range(0,3*A,3))if mechanism=='CL'else[83*a//A for a in range(A)];out=[]
    for body in packet:
        deck=[q.index(y)for y in range(83)];text=[];row=[]
        for t,v in enumerate(body):
            shift=0 if mechanism=='CL'else sum(a+1 for a in text[-3:])
            if decode:
                site=deck.index(v)
                if site not in bank:return None
                a=(bank.index(site)-shift)%A;row.append(a)
            else:
                a=v;row.append(deck[bank[(a+shift)%A]])
            pull=pulls[a]if mechanism=='CL'else pulls[text[t-3]]if t>=3 else list(range(1,83))+[0]
            deck=[deck[p]for p in pull];text.append(a)
        out.append(row)
    return out

def physical(key,mechanism,A,text,cipher):
    w,q,_=tables(key,mechanism,A)
    if mechanism=='CL':return cl_physical(w,q,text,cipher,A=A)
    # Independent card-position path, as opposed to production deck pulls.
    bank=[83*a//A for a in range(A)];inside=bank[:14];outside=[p for p in range(83)if p not in bank][:13];swaps=[]
    for a in range(A):
        trans=list(range(83))
        for group in [inside,outside]:
            M=len(group)+len(group)%2;r=(a+w[a%6])%(M-1);ring=list(range(1,M));seq=[0]+ring[r:]+ring[:r]
            ranks=[z for i in range(M//2)if seq[i]<len(group)and seq[-1-i]<len(group)for z in [seq[i],seq[-1-i]]]
            ranks +=[z for z in range(len(group))if z not in ranks]
            for k in [0,2,4]:
                x,y=group[ranks[k]],group[ranks[k+1]];trans[x],trans[y]=trans[y],trans[x]
        swaps.append(trans)
    count=0
    for body,observed in zip(text,cipher):
        pos=q[:]
        for t,(a,c)in enumerate(zip(body,observed)):
            assert pos[c]==bank[(a+sum(x+1 for x in body[max(0,t-3):t]))%A]
            pos=[(p-1)%83 for p in pos]
            if t>=3:pos=[swaps[body[t-3]][p]for p in pos]
            count+=1
    return count

def write_binary(path,keys,mechanism,A):
    with path.open('wb')as f:
        f.write(struct.pack('<4I',990,len(keys),A,int(mechanism!='CL')))
        for key in keys:
            w,q,pulls=tables(key,mechanism,A)
            bank=list(range(0,3*A,3))if mechanism=='CL'else[83*a//A for a in range(A)]
            inverse=[-1]*83
            for a,p in enumerate(bank):inverse[p]=a
            f.write(bytes(q));f.write(bytes(v+1 for v in inverse))
            for pull in pulls:f.write(bytes(pull))
