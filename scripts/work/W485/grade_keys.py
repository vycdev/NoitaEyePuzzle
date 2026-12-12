"""Paired effects of independent encryption keys. Evaluate only after both seals."""
from common import *
from keys import ARMS
from grade_rep import compare,owner,interval
from evaluate import units

def grade(rec,book_i):
    base,_=s.tree_source(book_i,s.derive(rec['master'],'source'),'P')
    text=s.graph_copy(base,s.FULL)
    groups=defaultdict(list)
    bad=set()
    direct=set()
    for st,i,x,j,y,d,*tail in rec['rows']:
        groups[st].append((i,x,j,y))
        if text[i][x]!=text[j][y]: bad.add((i,x,j,y))
        if d: direct.add((i,x,j,y))
    mirrors=owner(rec['raw'])
    data=[rec['master'],len(rec['rows']),len(bad),len(direct),len(direct&bad)]
    for j in range(4):
        scores={tuple(r[1:5]):r[6+j] for r in rec['rows']}
        picked={tuple(r[1:5]) for r in rec['rows'] if r[10+j]}
        check=pick(groups,scores,direct,ARMS[j],rec['master'])[0]
        assert picked==check
        n,v=compare(groups,scores,bad)
        n2=v2=0
        for g in groups.values():
            c,_,p,count=units([[scores[e],int(e in direct),int(e in picked)] for e in g],
                              [e not in bad for e in g])
            n2+=count
            v2+=sum(c[i] for i in p)
        assert [n,v]==[n2,v2]
        pairs=delta=0
        for e,f in mirrors.items():
            if (e in bad)==(f in bad): continue
            if e in bad: e,f=f,e
            pairs+=1
            delta+=(scores[e]>scores[f])-(scores[e]<scores[f])
        data.append([n,v,pairs,delta,len(bad&picked),sum(scores[e]>0 for e in bad),
                     sum(scores[e]>0 for e in scores)])
    return data

def summarize(rows,lang):
    out=dict(n=len(rows),counts=[sum(r[k] for r in rows) for k in range(1,5)])
    def report(x,arm):
        return [len(x),mean(x),interval(x,rng('keys/'+lang+'/'+arm,'boot'))]
    arrays=[]
    for j,arm in enumerate(ARMS,5):
        a=[.5+r[j][1]/(2*r[j][0]) for r in rows if r[j][0]]
        m=[.5+r[j][3]/(2*r[j][2]) for r in rows if r[j][2]]
        g=[(r[4]-r[j][4])/r[3] for r in rows]
        out[arm]=dict(auc=report(a,arm+'-auc'),mirror=report(m,arm+'-mirror'),
                      gain=report(g,arm+'-gain'),counts=[sum(r[j][k] for r in rows) for k in range(4,7)])
        arrays.append([a,m,g])
    for h,metric in enumerate(['auc','mirror','gain']):
        delta=[x-y for x,y in zip(arrays[-1][h],arrays[0][h])]
        out['change-'+metric]=report(delta,'change-'+metric)
        if h==0 and lang!='all':
            rand=rng('keys/'+lang+'/change-auc','flip')
            target=sum(delta)
            out['p']=(1+sum(sum(d if rand.getrandbits(1) else -d for d in delta)>=target-1e-12
                            for q in range(9999)))/10000
    return out

def main():
    start=time.monotonic()
    books=[book(l) for l in ('EN','FI')]
    paths=[WORK/f'keys{h}.json' for h in range(2)]
    for h,p in enumerate(paths):
        assert sha256(p.read_bytes()).hexdigest()==read(OUT/f'key_seal{h}.json')['rank']['sha256']
    rows=[]
    for h,p in enumerate(paths):
        for i,rec in enumerate(read(p)):
            assert rec['master']==BASE+20000+600*h+i
            rows.append(grade(rec,books[i%2]))
    summary={lang:summarize([r for r in rows if (r[0]-BASE)%2==j or j==2],lang)
             for j,lang in enumerate(('EN','FI','all'))}
    low=min(1,2*min(summary[l]['p'] for l in ('EN','FI')))
    for lang in ('EN','FI'):
        summary[lang]['holm']=max(low,summary[lang]['p'])
    save(OUT/'keys.json',dict(summary=summary,rows=rows,seconds=time.monotonic()-start))
    print(summary['all'])
    print([(l,summary[l]['distinct']['auc'],summary[l]['holm']) for l in ['EN','FI']])
if __name__=='__main__': main()
