"""Synthetic positive-support check of the original W548 vote."""
from screen import *

def create(x,fixed,i):
    g=rng('restore',i)
    w=draw(setup(x,fixed),g)
    priority=g.sample(range(83),83)
    pos,neg=[],[]
    for b,names,m in zip(w,eligible(w,fixed),fixed):
        repeated=sorted((v for v in names if b.count(v)>=2),key=b.index)
        occupied=set(b)-set(repeated)
        chosen=[v for v in priority if v not in occupied][:len(repeated)]
        assert len(chosen)==len(repeated)
        for out,new in [(pos,chosen),(neg,g.sample(chosen,len(chosen)))]:
            mapping=dict(zip(repeated,new))
            y=[mapping.get(v,v) for v in b]
            assert all(y[j]==b[j] for j in m)
            assert all(v!=u for v,u in zip(y,y[1:]))
            assert sorted(Counter(y).values())==sorted(Counter(b).values())
            assert set(mapping.values()).isdisjoint(occupied)
            out.append(y)
    assert eligible(pos,fixed)==eligible(neg,fixed)
    return pos,neg

def evaluate(x,fixed,key):
    s=[[v for v in names if w.count(v)>=2] for names,w in zip(eligible(x,fixed),x)]
    def stats(w):
        result=score(project(w,s))
        assert result==replay(w,fixed)
        return result
    actual=stats(x)
    n,f,d=totals(actual)
    plan=setup(x,fixed)
    hits=[0,0]
    sizes=Counter()
    for i in range(199):
        z,a,b=totals(stats(draw(plan,rng('restore-'+key,i))))
        sizes[z]+=1
        hits[0]+=not z or a*n>=f*z
        hits[1]+=not z or b*n>=d*z
    adj=holm(hits,199)
    return dict(observed=actual,totals=[n,f,d],sizes=sizes,hits=hits,holm=adj,
                call=n>0 and min(f,d)>0 and max(adj)<=.05)

def run():
    t=time.monotonic()
    x,fixed=load()
    out={'common':[],'independent':[]}
    for i in range(24):
        pos,neg=create(x,fixed,i)
        for key,w in [('common',pos),('independent',neg)]:
            row=evaluate(w,fixed,f'{key}-{i}')
            if key=='common': assert row['totals'][0]==row['totals'][1]
            out[key].append(row)
    for k,rows in out.items():
        print(k,sum(c['call'] for c in rows),[c['totals'][0] for c in rows])
    out['seconds']=time.monotonic()-t
    (OUT/'restore.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'])

if __name__=='__main__': run()
