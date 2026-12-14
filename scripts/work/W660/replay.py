"""Re-read raw CSV and enumerate source pairs without wildcard indexing."""
from pathlib import Path
import csv, re, unicodedata, json, time, itertools
from collections import Counter
D=Path('results/work/W660')

def read(raw=False):
    book=Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text('utf-8-sig')
    runos=[]
    for i,line in enumerate(book.splitlines(),1):
        if line.startswith('*** END OF THE PROJECT GUTENBERG'):break
        if re.fullmatch(r' {2,4}[A-ZÄÖÅ][a-zäöå]+ runo *',line):
            runos.append([])
        elif runos:
            words=[''.join(g) for ok,g in itertools.groupby(unicodedata.normalize('NFC',line).upper(),str.isalpha) if ok]
            if words:runos[-1].append((i,words))
    assert len(runos)==50
    if raw:return runos
    records={}
    for n,r in enumerate(runos,1):
        for (i,w),(j,v) in zip(r,r[1:]):
            if len(''.join(w+v))>=20:records[i]=(n,j,w,v)
    return records

def pairs(records):
    out={'exact':[],'word':[]}
    for i,(r,h,a,c) in records.items():
        if r!=4:continue
        s=''.join(a)
        if len(s)<12:continue
        for j,(n,k,b,d) in records.items():
            if n==4:continue
            if s==''.join(b):
                arm='exact'
            elif len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1 and sum(len(x) for x,y in zip(a,b) if x==y)>=12:
                arm='word'
            else:continue
            if ''.join(c)!=''.join(d):out[arm].append([i,j])
    return out

def csv_rows():
    rows={h+str(i):[] for i in range(1,6) for h in 'EW' if h!='W' or i!=5}
    with open('data/derived/trigrams.csv') as fp:
        for v in csv.DictReader(fp):
            if int(v['index'])>=2:
                rows[v['message'][0].upper()+v['message'][-1]].append(int(v['value']))
    return list(rows.values())

def flag(w):
    return ''.join(c if i%2==0 else c.lower() for c,g in itertools.groupby(''.join(w)) for i,_ in enumerate(g))

def check(t,x):
    for j in range(len(t)):
        for i in range(j):
            if (t[i]==t[j])!=(x[i]==x[j]):return j
    return len(t)

def merge(a,x,b,y):
    # Check rank -> letter functions agree on overlaps and disjoint images elsewhere.
    left=dict(zip(x,a))
    right=dict(zip(y,b))
    return all((l==r)==(s==t) for l,s in left.items() for r,t in right.items())

def run():
    t0=time.perf_counter()
    rec=read()
    arms=pairs(rec)
    old=json.loads((D/'pairs.json').read_text())
    assert arms==old['arms']
    assert all(list(rec[int(i)][:2])==v for i,v in old['locations'].items())
    stats=json.loads((D/'local.json').read_text())
    main=json.loads((D/'primary.json').read_text())
    rows=csv_rows()
    full={};sequences={}
    count=0
    for k,data in stats.items():
        i=int(k)
        t=''.join(map(flag,rec[i][2:]))
        sequences[i]=t
        hits=[]
        h=Counter()
        for p,row in enumerate(rows):
            for s in range(len(row)-len(t)+1):
                w=row[s:s+len(t)]
                n=check(t,w)
                h[n]+=1
                if n==len(t):hits.append((p,s,w))
                if [p,s]==data['first']:assert n==data['best']
        assert {str(i):v for i,v in h.items()}==data['hist']
        assert h[max(h)]==data['ties'] and max(h)==data['best']
        full[i]=hits
        count+=sum(h.values())
    for arm,ps in arms.items():
        hits=[];total=0
        for i,j in ps:
            a,b=sequences[i],sequences[j]
            X=[len(r)+1-len(a) for r in rows]
            Y=[len(r)+1-len(b) for r in rows]
            total+=sum(X)*sum(Y)-sum(m*n for m,n in zip(X,Y))
            for p,s,v in full[i]:
                for q,k,w in full[j]:
                    if p!=q and merge(a,v,b,w):hits.append([i,j,p,s,q,k])
        assert total==main[arm]['totals']['menu'] and hits==main[arm]['hits']
        for i,j,p,s,q,k,c,freq in main[arm]['plants']:
            a,b=sequences[i],sequences[j]
            rank={v:l for l,v in enumerate(sorted(set(a+b)))}
            x=list(map(rank.get,a));y=list(map(rank.get,b))
            bad=[82 if v==c else r for v,r in zip(b,y)]
            assert check(a,x)==len(a) and check(b,bad)==check(b,y)==len(b)
            assert merge(a,x,b,y) and not merge(a,x,b,bad)
    audit=dict(distinct_starts=count,ids=len(stats),pairs={a:len(v) for a,v in arms.items()},seconds=time.perf_counter()-t0)
    print(audit)
    (D/'replay.json').write_text(json.dumps(audit)+'\n')
if __name__=='__main__':run()
