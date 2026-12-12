"""When can an exchange be invisible at the end of a repeated-letter span?"""
from itertools import permutations,combinations
from replay import evaluate,packet,OUT,t,np,perf_counter,Counter
from transfer import intervals


def tiny():
    counts=Counter()
    for size in range(2,7):
        for base in permutations(range(size)):
            for u,v in combinations(range(size),2):
                swap=list(base)
                swap[u],swap[v]=swap[v],swap[u]
                def length(b,z):
                    x=b[z]
                    k=1
                    while x!=z:
                        x=b[x]
                        k+=1
                    return k
                split=min((base,swap),key=lambda b:length(b,u))
                for start in range(size):
                    x=y=start
                    h=0
                    for _ in range(24):
                        if not h and x in (u,v):
                            m=length(split,x)
                            n=length(split,u+v-x)
                            h=1
                        elif h:
                            h+=1
                        x=base[x]
                        y=swap[y]
                        if h:
                            q,r=divmod(h-1,m+n)
                            assert (x==y)==(r>=n and (q+1)*n%m==0)
                            if x==y:
                                counts['returns']+=1
                        else:
                            assert x==y
                        counts['checks']+=1
    return counts


def audit(index):
    p,key=packet(index)
    _,src,rows,keep,ids=evaluate(p,key,True,True)
    base=p['menu'][key['index']]
    # Distance along true permutation. An exchange affects B^26(0) or an
    # earlier step iff one of the two arguments occurs before step 26.
    dist=np.full((83,83),999,dtype=int)
    lengths=np.zeros(83,int)
    for i in range(83):
        x=i
        while dist[i,x]==999:
            dist[i,x]=lengths[i]
            x=base[x]
            lengths[i]+=1
    cuts=np.array(list(combinations(range(83),2)))[ids]
    same=dist[0,cuts].min(axis=1)>=26
    rows=rows[same]
    u,v=cuts[same].T
    # If already split the original cycles give m,n. Otherwise cutting at
    # u,v makes the cycle of u as long as the original v-to-u distance.
    separate=dist[u,v]==999
    mu=np.where(separate,lengths[u],dist[v,u])
    mv=np.where(separate,lengths[v],dist[u,v])
    ends={(i[0],i[-1]) for i in intervals(src)}
    end_fail=np.zeros(len(rows),bool)
    some_fail=end_fail.copy()
    interior=end_fail.copy()
    end_return=end_fail.copy()
    safe=np.ones(len(rows),bool)
    out=Counter()
    refs=[]
    for j,c in enumerate(src):
        z=key['bank'][t.w.LETTERS.index(chr(c))]
        for _ in range(j%25+2):
            z=base[z]
        refs.append(z)
    starts=set(i for i,j in ends)
    for i,j in combinations(range(225),2):
        if src[i]!=src[j] or i%25==j%25:
            continue
        if i%25>j%25:
            i,j=j,i
        z=refs[i]
        du,dv=dist[z,u],dist[z,v]
        h=j%25-i%25-np.minimum(du,dv)
        hit=h>0
        m=np.where(du<dv,mu,mv)
        n=mu+mv-m
        q,r=np.divmod(h-1,m+n)
        back=hit&(r>=n)&(((q+1)*n)%m==0)
        fail=hit&~back
        assert np.array_equal(fail,rows[:,i]!=rows[:,j])
        some_fail|=fail
        if i in starts:
            interior|=fail
        if (i,j) in ends:
            end_fail|=fail
            end_return|=back
            # Earliest post-contact return, for the encountered orientation.
            earliest=m//np.gcd(m,n)*(m+n)-m+1
            safe&=(h<earliest)
        out['crossings']+=int(hit.sum())
        out['returns']+=int(back.sum())
    assert np.array_equal(some_fail,interior)
    assert not (safe&end_return).any()
    assert not (some_fail&~end_fail&~end_return).any()
    out.update(same=len(rows),pass_end=int((~end_fail).sum()),
               safe_pass=int((safe&~end_fail).sum()),
               hidden_return=int((end_return&~end_fail).sum()),
               missed=int((some_fail&~end_fail).sum()))
    return dict(rune=p['rune'],**out)


if __name__=='__main__':
    start=perf_counter()
    small=tiny()
    results=[]
    for which in ['train','test']:
        for row in t.load(OUT/(which+'.json'))['records']:
            result=audit(row['index'])
            old=t.load(OUT/'endpoint.json')['records'][len(results)]
            for k in ('crossings','returns'):
                assert result[k]==old['counts'][k]
            assert result['missed']==old['same']['missed_repeat']
            results.append(result)
    print(small,flush=True)
    t.save(OUT/'return_rule.json',dict(tiny=small,records=results,seconds=perf_counter()-start))
