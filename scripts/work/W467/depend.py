"""Partial coupling of fair signs across all perfect matchings of six panels."""
from verify import *
from math import prod
from functools import lru_cache

def matching(indices):
    if not indices:
        yield ()
        return
    for j in indices[1:]:
        for rest in matching([x for x in indices[1:] if x!=j]):
            yield ((indices[0],j),)+rest

matchings=list(matching(list(range(6))))
assert len(set(matchings))==15
orientations=list(product((-1,1),repeat=6))

@lru_cache(None)
def weights(match,q):
    # rho=q/4, one paired orientation has probability (4+q*s*t)/16.
    row=[prod(4+q*s[i]*s[j] for i,j in match) for s in orientations]
    check=Counter()
    for linked in product([0,1],repeat=3):
        mass=prod(q if flag else 4-q for flag in linked)
        groups=list(range(6))
        for flag,(i,j) in zip(linked,match):
            if flag:groups[j]=i
        for s in orientations:
            if all(s[i]==s[j] for i,j in enumerate(groups)):check[s]+=mass*2**sum(linked)
    assert sum(row)==4096 and row==[check[s] for s in orientations]
    return row

def main():
    start=time.monotonic()
    stats=defaultdict(Counter)
    details={}
    for dense in (False,True):
        key=load(G/('dense_key.json' if dense else 'key.json'))
        obs=load(G/('dense_fit.json' if dense else 'fits.json'))
        flat=load(G/('dense.json' if dense else 'flat.json'))
        for (tag,mode,profile,arm),(_,fit,_),seq in zip(key['index'],obs,flat):
            if profile!='clean' or arm!='plant':continue
            dose=tag.split('.')[1] if dense else '06'
            row=stats['.'.join([dose,mode,tag[:2]])]
            if fit is None:
                row['capped']+=1
                continue
            a,b=fit['roles'][:3],fit['roles'][3:]
            table=[]
            for i in TEST:
                suffix=seq[i][24:]
                table.append([counts(suffix[::-1],a,b),counts(suffix,a,b)])
            d=sum(f-r for f,r in fit['fr'])
            idx=[j for j,s in enumerate(orientations) if sum(u-v for (u,v) in
                 (pair[z==1] for z,pair in zip(s,table)))>=d]
            assert len(idx)==fit['p']
            distribution=[[sum(weights(m,q)[i] for i in idx) for m in matchings] for q in range(5)]
            assert distribution[0][0]==fit['p']*64 and distribution[4][0]==fit['g']*512
            rec=key['records'][tag]
            exact=[set(a),set(b)]==[{rec['names'][c+str(i)] for i in range(3)} for c in 'AB']
            if exact:
                active=sum(f!=r for f,r in fit['fr'])
                assert all(f>=r for f,r in fit['fr'])
                for q,v in enumerate(distribution):
                    for m,tail in zip(matchings,v):
                        links=sum(fit['fr'][i][0]>0 and fit['fr'][j][0]>0 for i,j in m)
                        assert tail*2**active*4**links==4096*(4+q)**links
                if fit['call']:row['active'+str(active)]+=1
            for q,v in enumerate(distribution):
                base=fit['call'] and exact
                row['worst'+str(q)]+=base and max(v)*20<=4096
                row['best'+str(q)]+=base and min(v)*20<=4096
            details[tag+'.'+mode]=distribution
    for group,row in sorted(stats.items()):
        print(group, [row['worst'+str(q)] for q in range(5)],row['active5'],row['active6'])
    (R/'depend.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,matchings=matchings,
                                         stats=stats,rank4096=details),separators=(',',':'))+'\n')
if __name__=='__main__':main()
