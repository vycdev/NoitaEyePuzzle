from common import *
from fractions import Fraction

def units(rows,truth):
    # Twice centered midrank for each score. Sum over positives = 2U - T*F.
    hist=Counter(r[-3] for r in rows)
    contrast=[sum(n*((r[-3]>k)-(r[-3]<k)) for k,n in hist.items()) for r in rows]
    diff=[r[-1]-r[-2] for r in rows]
    positives=[i for i,v in enumerate(truth) if v]
    t=len(positives)
    return contrast,diff,positives,t*(len(rows)-t)

def bootstrap(data,label):
    groups=[[row['gain'] for row in data if row['lang']==l and row['gain']!=None] for l in ('EN','FI')]
    r=rng(label,'bootstrap')
    values=sorted(sum(sum(r.choices(g,k=len(g))) for g in groups)/sum(map(len,groups))
                  for i in range(1999))
    return [values[49],values[1949]]

def evaluate(packet,kind,B=999):
    arm,master=packet['arm'],packet['master']
    groups=defaultdict(list)
    counts=Counter()
    for st,*row in packet['rows']:
        groups[st].append(row)
        k=kind(tuple(row[:4]))
        counts[k]+=1
        counts[f'{k}/{row[4]}']+=1
        for flag,mask in zip(('d','p'),row[-2:]):
            if mask: counts[flag+'/'+k]+=1
    auc=[0]*(B+1)
    gain=[0]*(B+1)
    pairs=var=den=0
    strata=[]
    for st,rows in sorted(groups.items()):
        truth=[kind(tuple(r[:4]))!='false' for r in rows]
        c,d,p,n=units(rows,truth)
        m=sum(r[-2] for r in rows)
        assert m==sum(r[-1] for r in rows)
        den+=m
        pairs+=n
        var+=n*int(any(c))
        a=sum(c[i] for i in p)
        b=sum(d[i] for i in p)
        auc[0]+=a
        gain[0]+=b
        strata.append([st,len(rows),len(p),m,n,a,b])
        if n and (any(c) or any(d)):
            r=rng('null/'+arm+'/'+str(st),master)
            complement=len(p)>len(rows)//2
            sign=-1 if complement else 1
            size=min(len(p),len(rows)-len(p))
            for j in range(1,B+1):
                ids=r.sample(range(len(rows)),size)
                auc[j]+=sign*sum(c[i] for i in ids)
                gain[j]+=sign*sum(d[i] for i in ids)
    A=[.5+a/(2*pairs) if pairs else None for a in auc]
    G=[b/den if den else None for b in gain]
    assert gain[0]==counts['d/false']-counts['p/false']
    return dict(master=master,lang=['EN','FI'][(master-BASE)%2],counts=counts,
                steps=packet['steps'],windows=len(packet['raw']),strata=strata,
                pairs=pairs,var=var,auc=A[0],gain=G[0],kept=den),A,G

def summarize(data):
    counts=Counter()
    for r in data: counts.update(r['counts'])
    a=[r['auc'] for r in data if r['pairs']]
    g=[r['gain'] for r in data if r['kept']]
    return dict(n=len(data),informative=len(a),vary=sum(r['var']>0 for r in data),
                pairs=sum(r['pairs'] for r in data),variable_pairs=sum(r['var'] for r in data),
                auc=mean(a) if a else None,n_gain=len(g),gain=mean(g) if g else None,
                wins=sum(v>0 for v in g),losses=sum(v<0 for v in g),
                changed=sum(r['steps']>0 for r in data),windows=sum(r['windows'] for r in data),
                kept=sum(r['kept'] for r in data),counts=counts)

def nulls(lists):
    raw=[]
    for values in lists:
        v=[sum(d) for d in zip(*values)]
        raw.append(sum(x>=v[0]-1e-12 for x in v)/len(v))
    adj=[0]*3
    prev=0
    for j,k in enumerate(sorted(range(3),key=raw.__getitem__)):
        prev=adj[k]=min(1,max(prev,(3-j)*raw[k]))
    return dict(raw=raw,holm=adj)

def packets():
    path=WORK/'rank.json'
    assert sha256(path.read_bytes()).hexdigest()==read(OUT/'seal.json')['rank']['sha256']
    rankings=iter(read(path))
    books=[book(l) for l in ('EN','FI')]
    for i in range(48):
        master=BASE+i
        attempt,offsets,arms=s.twins(books[i%2],master)
        for (c,text,w),arm in zip(arms,('plant','twin')):
            rec=next(rankings)
            assert rec['master']==master and rec['arm']==arm
            assert restore(books[i%2],dict(master=master,offsets=offsets),w)==text
            assert circular(text,s.key(master+100000*attempt))==c
            yield rec,text,w,attempt
    assert next(rankings,None)==None

def main():
    start=time.monotonic()
    lists=[[],[],[]]
    data={'plant':[],'twin':[]}
    for rec,text,w,t in packets():
        row,A,G=evaluate(rec,classify(text,w),999 if w else 0)
        row['attempt']=t
        data[rec['arm']].append(row)
        if w and row['pairs']: lists[int(row['lang']=='FI')].append(A)
        if w and row['kept']: lists[-1].append(G)
    summary={}
    for arm,rows in data.items():
        summary[arm]={lang:summarize([r for r in rows if r['lang']==lang or lang=='all'])
                      for lang in ('EN','FI','all')}
    summary.update(null=nulls(lists),ci=bootstrap(data['plant'],'primary'),seconds=time.monotonic()-start)
    save(OUT/'primary.json',dict(summary=summary,data=data))
    print(json.dumps(summary))
if __name__=='__main__': main()
