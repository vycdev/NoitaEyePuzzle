from evaluate import *
from replicate import record

def owner(raw):
    candidates=defaultdict(list)
    for i,x,j,y,n in margin(raw):
        for d in range(n):
            candidates[i,x+d,j,y+d].append((-n,-min(d,n-1-d),i,x,j,y))
    mirrors={}
    for e,v in candidates.items():
        n,depth,i,x,j,y=min(v)
        k=-n-1-(e[1]-x)
        f=i,x+k,j,y+k
        if e<f and min(candidates[f])==min(v):
            mirrors[e]=f
    return mirrors

def compare(groups,scores,bad):
    pairs=diff=0
    for g in groups.values():
        u=Counter(scores[e] for e in g if e not in bad)
        v=Counter(scores[e] for e in g if e in bad)
        for a,p in u.items():
            for b,q in v.items():
                pairs+=p*q
                diff+=p*q*((a>b)-(a<b))
    return pairs,diff

def expected(groups,scores,kept,bad):
    errors=random_errors=0
    for g in groups.values():
        k=len(kept.intersection(g))
        random_errors+=k*len(bad.intersection(g))/len(g)
        for j in sorted({scores[e] for e in g},reverse=True):
            block=[e for e in g if scores[e]==j]
            n=min(k,len(block))
            errors+=n*len(bad.intersection(block))/len(block)
            k-=n
            if not k: break
    return errors,random_errors

def grade(rec,text):
    groups=defaultdict(list)
    fine=defaultdict(list)
    d=set()
    bad=set()
    for st,i,x,j,y,a,k,p,b,q in rec['rows']:
        e=i,x,j,y
        groups[st].append(e)
        fine[st,i,j].append(e)
        if k: d.add(e)
        if text[i][x]!=text[j][y]: bad.add(e)
    mirrors=owner(rec['raw'])
    result=[len(rec['rows']),len(bad),len(d),len(bad&d)]
    for si,pi in [(5,7),(8,9)]:
        scores={tuple(r[1:5]):r[si] for r in rec['rows']}
        kept={tuple(r[1:5]) for r in rec['rows'] if r[pi]}
        assert len(kept)==len(d)>0
        pairs,diff=compare(groups,scores,bad)
        n,u=compare(fine,scores,bad)
        m=v=var=0
        for e,f in mirrors.items():
            if (e in bad)==(f in bad): continue
            if e in bad: e,f=f,e
            m+=1
            var+=scores[e]!=scores[f]
            v+=(scores[e]>scores[f])-(scores[e]<scores[f])
        er,ra=expected(groups,scores,d,bad)
        result.append([len(kept&bad),er,ra,pairs,diff,n,u,m,v,var])
    return result

def interval(values,r):
    v=sorted(sum(r.choices(values,k=len(values)))/len(values) for i in range(1999))
    return [v[49],v[1949]]

def metrics(data,j,lang,tests):
    auc=defaultdict(list)
    comparisons=Counter()
    gains=[]
    actual=exp=rand=0
    for row in data:
        total,bad,k,d=row[:4]
        p,er,ra,n,a,m,b,o,c,var=row[j]
        actual+=p
        exp+=er
        rand+=ra
        gains.append([(d-p)/k,(d-er)/k,(ra-er)/k])
        for name,count,diff in [('primary',n,a),('pair',m,b),('across',n-m,a-b),('mirror',o,c)]:
            if count:
                auc[name].append(.5+diff/(2*count))
                comparisons[name]+=count
        comparisons['mirror_nonzero']+=var
    label='rep/'+('original' if j==4 else 'interior')+'/'+lang
    r=rng(label,'flip')
    delta=[a-.5 for a in auc['mirror'] if a!=.5]
    wins=sum(sum(x if r.getrandbits(1) else -x for x in delta)>=sum(delta)-1e-12
             for _ in range(9999))
    tests[label]=(wins+1)/10000
    return dict(auc={k:[len(v),mean(v),interval(v,rng(label,'boot' if k=='mirror' else 'boot/'+k))]
                     for k,v in auc.items()},mirror_directions=[sum(x>0 for x in delta),sum(x<0 for x in delta)],
                comparisons=comparisons,false=[actual,exp,rand],
                gains=[[mean(v),interval(v,rng(label,'gain/'+str(t)))] for t,v in enumerate(zip(*gains))])

def main():
    start=time.monotonic()
    report=read(OUT/'primary.json')['data']['plant']
    for rec,text,w,t in packets():
        if not w: continue
        row=report[(rec['master']-BASE)]
        c=circular(text,s.key(rec['master']+t*100000))
        check=grade(record(c,rec['master'],rec['raw']),text)
        assert check[3]-check[4][0]==round(row['gain']*row['kept'])
        n,a=check[4][3:5]
        assert n==row['pairs'] and (not n or abs(row['auc']-.5-a/(2*n))<1e-14)
    path=WORK/'rep.json'
    assert sha256(path.read_bytes()).hexdigest()==read(OUT/'rep_seal.json')['rank']['sha256']
    books=[book(lang) for lang in ('EN','FI')]
    rows=[]
    for i,rec in enumerate(read(path)):
        if time.monotonic()-start>900: break
        master=BASE+1000+i
        assert master==rec['master']
        base,_=s.tree_source(books[i%2],s.derive(master,'source'),'P')
        text=s.graph_copy(base,s.FULL)
        rows.append(grade(rec,text))
    summary={}
    tests={}
    for idx,lang in enumerate(['EN','FI']):
        data=rows[idx::2]
        summary[lang]=dict(n=len(data),totals=[sum(row[k] for row in data) for k in range(4)],
                           original=metrics(data,4,lang,tests),interior=metrics(data,5,lang,tests))
    prev=0
    adjusted={}
    for i,k in enumerate(sorted(tests,key=tests.get)):
        prev=adjusted[k]=max(prev,min(1,tests[k]*(len(tests)-i)))
    summary.update(raw=tests,holm=adjusted,seconds=time.monotonic()-start)
    save(OUT/'rep.json',dict(summary=summary,rows=rows))
    print(json.dumps(summary))
if __name__=='__main__': main()
