"""Independent W506 review and synchronized label null."""
from pathlib import Path
import csv
import json
import random
import hashlib
import time
from itertools import groupby, permutations
from screen import OUT, BULK, verse, ABC

alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '+''.join(map(chr,range(33,65)))+''.join(map(chr,range(91,112)))
assert alphabet==ABC


def walk(order):
    live=[True]*83
    pos=0
    picks=[]
    for i in range(83):
        left=order[i%4]
        while left:
            left-=live[pos]
            pos=(pos+1)%83
        picks.append((pos-1)%83)
        live[picks[-1]]=False
    phrase=''.join('UUSIA'+'SALAISUUKSIA')
    return picks,[ord(phrase[x%len(phrase)])-65 for x in picks]


def permute(seq,prng):
    a=list(seq)
    for i in range(len(a)-1,0,-1):
        j=prng.randrange(i+1)
        a[j],a[i]=a[i],a[j]
    return a


def sample(packet,label,index):
    prng=random.Random(int(hashlib.sha256(('W506|%s|%d'%(label,index)).encode()).hexdigest(),16))
    if label=='R':
        p=permute([x for x in range(83) if x!=66],prng)
        p.insert(66,66)
        assert sorted(p)==list(range(83)) and p[66]==66
        return [[p[x] for x in row] for row in packet]
    out=[]
    for row in packet:
        while True:
            new=permute(row,prng)
            if all(x!=y for x,y in zip([66]+new,new)):
                out.append(new)
                break
    return out


def reading(packet,tables):
    return [''.join(map(str.__getitem__,tables,row)) for row in packet]


def runs(packet,tables):
    longest=0
    for row in packet:
        n=0
        for table,x in zip(tables,row):
            if table[x]:
                n+=1
                if n>longest:
                    longest=n
            else:
                n=0
    return longest


def main():
    start=time.perf_counter()
    primary=json.loads((OUT/'screen.json').read_text())
    review=(BULK/'read.txt').read_text()
    assert hashlib.sha256(review.encode()).hexdigest()==primary['review_sha256']
    lines=review.splitlines()
    with open('data/derived/trigrams.csv') as f:
        packet=[[int(x['digits_base5'],5) for x in rows][2:]
                for name,rows in groupby(csv.DictReader(f),lambda x:x['message'])]
    tables=[]
    for i,a in enumerate(primary['arms']):
        picks,k=walk(a['order'])
        assert picks==a['picks'] and k==a['ranks']
        offsets=[(-a['sign']*x)%83 for x in k]
        table=[alphabet[j:]+alphabet[:j] for j in offsets]*2
        tables.append(table)
        actual=reading(packet,table)
        assert actual==lines[10*i+1:10*i+10]
        n,p,j=primary['actual'][i]
        print(i, a['order'], n, repr(actual[p][j:j+n])) if i in (0,1,2,3,17,43) else None
    assert {tuple(a['order']) for a in primary['arms']}==set(permutations([8,12,14,34]))
    flags=[[bytes(c.isalpha() or c==' ' for c in row) for row in t] for t in tables]
    scores=[runs(packet,t) for t in flags]
    assert scores==[s[0] for s in primary['actual']]
    plants=[]
    for i,t in enumerate(tables):
        texts=list(verse())
        for j in (0,9):
            synthetic=[[s.index(c) for s,c in zip(t,body)] for body in texts[j:j+9]]
            vals=[runs(synthetic,f) for f in flags]
            assert vals[i]==135
            plants.append(max(vals[:i]+vals[i+1:]))
    result=dict(runners=plants)
    for label,count in [('N',99),('R',999)]:
        best=-1
        maxima=[]
        for index in range(count):
            sample_rows=sample(packet,label,index)
            vals=[runs(sample_rows,t) for t in flags]
            if label=='N':
                assert vals==primary['null'][index]
            maxima.append(max(vals))
            if max(vals)>best:
                best=max(vals)
                arm=vals.index(best)
                winner=reading(sample_rows,tables[arm])
                selected=[index,arm,best]
        if label=='N':
            assert winner==lines[-9:]
        else:
            (BULK/'R.txt').write_text('\n'.join(winner)+'\n')
        p=(1+sum(v>=max(scores) for v in maxima))/(count+1)
        result[label]=dict(maxima=maxima,selected=selected,p=p)
        print(label,p,selected,flush=True)
    result['seconds']=time.perf_counter()-start
    print(result['seconds'],min(plants),max(plants))
    (OUT/'audit.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
