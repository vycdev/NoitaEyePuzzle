"""Follow-up 8. Identify the possible intervening shuffles and their implied decks."""
from collections import Counter
from fractions import Fraction as F
from model import S, M, P, base, save, pm, sha, pop_shuffle
from geometry import rational,splitter
from prescribed import measure,TABLE
from shared import cover
from deal_domain import domain,convert,Nodes
from coverage import Occurrences
from shared_witness import boundaries,verify,exchange,removed


def pieces(alt,b):
    poly=domain(S)
    free=[]
    check=cover(alt,free)
    assert '30' not in map(str,check['depths'])
    yield (31,'free'),free
    if alt:
        xs=[]
        x=TABLE
        for i in range(25000):
            q,r=divmod(82*x,P)
            xs.append((x,P-r,1<<q))
            x=(x+(-x*5790%16807)*P)//16807
    else:
        xs=Occurrences([TABLE*pow(M,-i,P)%P for i in range(25000)]).index
    for k,h in [(30,'top'),(31,'top'),(31,'reflected')]:
        good=[]
        row=measure(poly,xs,k,h,1,b,alt,good)
        assert row['full']
        yield (k,h),good


def events():
    for x,m,s in [(TABLE,30,1),(S,83,0)]:
        for i in range(m-1,-s,-1):
            x=x*M%P
            if i:
                yield x,P-i*x%P


def first(polys,b):
    # For each admitted shape make all these outputs constant.
    regions=[convert(shape) for shape,_,_ in polys]
    for x,c in events():
        new=[]
        for shape in regions:
            new.extend(child for _,child in splitter(P)(shape,x,c))
        b.check(len(new)-len(regions))
        regions=new
    counts=Counter()
    witnesses={}
    for shape in regions:
        poly=rational(shape)
        pt=base.center(poly)
        s,perm,js=exchange(pt,TABLE,30,1)
        v,deck,z=exchange(pt,s,83,0)
        assert s==S and v==278659395
        key=bytes(perm),bytes(deck)
        counts[key]+=2*base.area(poly)
        witnesses[key]=pt
    assert sum(counts.values())==sum(2*base.area(poly) for poly,_,_ in polys)
    return counts,witnesses


def second_domain(b):
    regions=[(domain(S),[])]
    x=TABLE
    for idx in list(range(29,-1,-1))+list(range(82,0,-1)):
        x=pm(x)
        if not idx:
            assert x==S
            continue
        q=idx*x//P
        form=(x,P,(q+1)*P-idx*x)
        new=[]
        for shape,forms in regions:
            signs=[a*x+v*P-form[2] for a,v in shape]
            if min(signs)<0<max(signs):
                for flag in (False,True):
                    child=base.clip(shape,form,flag)
                    assert base.area(child)
                    new.append((child,forms+[(form,flag)]))
            else:
                new.append((shape,forms))
        b.check(len(new)-len(regions))
        regions=new
    result=[]
    for shape,forms in regions:
        pt=base.center(shape)
        s,perm=removed(pt,TABLE,30,1)
        v,deck=removed(pt,s,83,0)
        assert s==S and v==278659395
        result.append((bytes(perm),bytes(deck),shape,forms))
    return result


def bbox(poly):
    a,b=zip(*poly)
    return min(a),max(a),min(b),max(b)


def second(polys,regions,b):
    # Independent order: start with complete deal + shuffle cells, intersect
    # their defining halfspaces with feasible pieces from the count verifier.
    bounds=[(bbox(poly),poly) for poly,_,_ in polys]
    counts=Counter()
    for perm,deck,shape,forms in regions:
        x,y,z,t=bbox(shape)
        for (u,v,w,r),poly in bounds:
            if x>=v or u>=y or z>=r or w>=t:
                continue
            for line,high in forms:
                poly=base.clip(poly,line,high)
                if len(poly)<3:
                    break
            if len(poly)>=3:
                counts[perm,deck]+=2*base.area(poly)
        b.check()
    return +counts


def run():
    b=Nodes()
    reference={}
    for label,polys in pieces(False,b):
        reference[label]=first(polys,b)
    budget=Nodes()
    domains=second_domain(budget)
    print('domains',len(domains),flush=True)
    records=[]
    u,rd=pop_shuffle(TABLE,30,1)
    assert u==S and list(rd)==exchange((F(0),F(1,2)),TABLE,30,1)[1]
    reference_js=base.deal(S)[1]
    for (k,h),polys in pieces(True,budget):
        counts,pts=reference[k,h]
        assert second(polys,domains,budget)==counts
        paired=[]
        for key in sorted(pts):
            pt=pts[key]
            hist=boundaries(pt,k,h)
            assert len(hist)==k
            r=verify(pt,k,h,hist[-1][0])
            assert r['shuffle_sha256']==sha(key[0]) and r['deal_sha256']==sha(key[1])
            assert r['deal_indices']==reference_js[:9]
            paired.append(dict(area=str(counts[key]),**r))
        stats=dict(rows=k,policy=h,shuffles=len({x for x,y in pts}),decks=len({y for x,y in pts}),
                 pairs=len(paired),has_R=any(x==rd for x,y in pts),
                 has_D=any(not r['different'] for r in paired),
                 earliest=sorted({min(r['different'],default=0) for r in paired}),
                 forced=sorted(set.intersection(*(set(r['different']) for r in paired))))
        print(stats,flush=True)
        records.append(dict(**stats,examples=paired))
    save('outcomes',dict(reference=list(rd),domains=len(domains),cases=records,
        time=b.report(),second=budget.report()))


if __name__=='__main__':
    run()
