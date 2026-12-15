"""Small independent check of the primary 64-character negative. Python standard library only."""
import csv
import json
import random
import re
import time
import unicodedata
from pathlib import Path


def moves(draws):
    p=2**31-1
    s=234899046
    b=list(range(83))
    for k in range(draws):
        s=s*16807%p
        i=82-k
        j=round(i*s/p)
        b[i],b[j]=b[j],b[i]
    step=list(range(83))
    for i in range(82,0,-1):
        s=s*16807%p
        j=round(i*s/p)
        step[i],step[j]=step[j],step[i]
    coords={}
    for i,g in enumerate(b):
        if g in coords:
            continue
        cycle=[i]
        while step[cycle[-1]]!=i:
            cycle.append(step[cycle[-1]])
        for t,r in enumerate(cycle):
            coords[b[r]]=i,len(cycle),t
    return b,step,coords


def check(text,pattern,p):
    # Return 1 for different cycles, 2 for a linear contradiction, 0 otherwise.
    seen={}
    for x,(c,m,t) in zip(text,pattern):
        if seen.setdefault(x,c)!=c:
            return 1
    if p==2:
        # Separate bit blocks for readers and step variables. The low bit is RHS.
        prefix=0
        pivots={}
        for x,(_,m,t) in zip(text,pattern):
            if m%2==0:
                v=(1<<(x+32)) | prefix | (t&1)
                while v>1 and v.bit_length() in pivots:
                    v^=pivots[v.bit_length()]
                if v==1:
                    return 2
                if v:
                    pivots[v.bit_length()]=v
            prefix^=2<<x
    else:
        prefix=[0]*61
        basis={}
        for x,(_,m,t) in zip(text,pattern):
            if m%p==0:
                v=prefix.copy()
                v[x]=1
                v[60]=t%p
                for j in range(60):
                    if v[j]:
                        if j not in basis:
                            inv=pow(v[j],-1,p)
                            basis[j]=[(k,b*inv%p) for k,b in enumerate(v) if b]
                            break
                        coeff=v[j]
                        for k,b in basis[j]:
                            v[k]=(v[k]-coeff*b)%p
                else:
                    if v[60]:
                        return 2
            prefix[30+x]=(prefix[30+x]+1)%p
    return 0


def main():
    rand=random.Random('W817/simple')
    for draws,p in [(9,2),(82,11),(83,2)]:
        b,s,c=moves(draws)
        for a in (27,30):
            for _ in range(16):
                r=rand.sample(range(83),a)
                d=[rand.randrange(32) for i in r]
                text=rand.choices(range(a),k=64)
                deck=b
                pattern=[]
                for x in text:
                    pattern.append(c[deck[r[x]]])
                    for j in range(d[x]):
                        deck=[deck[i] for i in s]
                assert check(text,pattern,p)==0
    start=time.process_time()
    rows={'east1':[],'east4':[]}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            if record['message'] in rows:
                a=rows[record['message']]
                assert len(a)==int(record['index'])
                a.append(int(record['digits_base5'],5))
    data=[]
    for lang,book in [('EN','english_pg5186'),('FI','finnish_pg7000')]:
        raw=Path('data/reference_texts/kalevala_'+book+'.txt').read_text(encoding='utf-8')
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='FI' else '')+' '
        words=re.findall('['+alpha[:-1]+']+',unicodedata.normalize('NFC',raw).upper())
        source=bytes(alpha.index(x) for x in ' '.join(words))
        starts=[0]+[j+1 for j,x in enumerate(source[:-64]) if x==len(alpha)-1]
        assert len(starts)==(145983 if lang=='EN' else 71536)
        for draws,p in [(9,2),(82,11),(83,2)]:
            b,s,c=moves(draws)
            for f in (1,3):
                for name,row in rows.items():
                    pattern=[c[g] for g in row[f:f+64]]
                    counts=[0,0,0]
                    for j in starts:
                        counts[check(source[j:j+64],pattern,p)]+=1
                    data.append([lang,draws,f,name,counts])
                    if time.process_time()-start>=70:
                        raise TimeoutError('UNKNOWN')
    out=dict(positive=96,rows=data,cpu=time.process_time()-start)
    Path('results/work/W817/simple.json').write_text(json.dumps(out)+'\n')
    print(out)


if __name__=='__main__':
    main()
