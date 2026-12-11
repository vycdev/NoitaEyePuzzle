"""Score sealed tickets, oracle ceilings and matched sign laws."""
from verify import *
from calibrate import factor_distribution,convolve,observed_rank,fixed_rank
from math import prod
from functools import lru_cache

def passes(fr):
    return sum(map(sum,fr))>=12 and sum(x>y for x,y in fr)>=2 and observed_rank(fr)<=3

def summary(fr):
    return dict(N=sum(map(sum,fr)),rank=observed_rank(fr),active=sum(x!=y for x,y in fr),
                positive=sum(x>y for x,y in fr),passed=passes(fr))

def support(t,roles):
    return [counts(t[i][24:],*roles) for i in TEST]

def schedule_test(t,plan,roles):
    endpoint=sorted(i for i,x,j in plan['sites']['plant'] if j>=0)
    pairs=[(i,j,j-i) for i,j in zip(endpoint[::2],endpoint[1::2])]
    dist=Counter()
    for flips in product([0,1],repeat=len(pairs)):
        changed=t[:]
        for (u,v,d),flip in zip(pairs,flips):
            if flip: changed[u],changed[v]=t[v],t[u]
        pair=tuple(counts(changed[24:],*roles))
        dist[pair]+=1
        if not any(flips):normal=pair
        if all(flips):reverse=pair
    assert dist==factor_distribution(t,roles,pairs)
    return dist,(normal,reverse)

def pair_law(t,plans,roles):
    h,signs=zip(*(schedule_test(t[i],plans[i],roles) for i in TEST))
    pooled=convolve(h)
    d=sum(x-y for (x,y),_ in signs)
    rank=sum(n for (x,y),n in pooled.items() if x-y>=d)
    calls=0
    check=Counter()
    for fr in product(*h):
        weight=prod(row[pair] for row,pair in zip(h,fr))
        check[sum(f-r for f,r in fr)]+=weight
        if passes(fr):calls+=weight
    assert sum(check.values())==sum(pooled.values())
    assert sum(n for delta,n in check.items() if delta>=d)==rank
    return dict(rank=rank,denom=sum(check.values()),size=calls),signs

@lru_cache(None)
def group_laws(signs):
    # Number of accepted assignments under independent and grouped references.
    output=[]
    groups=[list(range(6)),[0,0,1,1,2,2]]
    for i,j in combinations(range(6),2):
        groups.append([i if u==j else u for u in range(6)])
    for group in groups:
        keys=sorted(set(group))
        raw=proper=0
        for flips in product([0,1],repeat=len(keys)):
            assign=dict(zip(keys,flips))
            fr=[s[assign[k]] for s,k in zip(signs,group)]
            raw+=passes(fr)
            values=[sum(x-y for (x,y),k in zip(fr,group) if k==u) for u in keys]
            rank=fixed_rank(tuple(sorted(map(abs,values))),sum(values))
            proper+=20*rank<=2**len(keys) and sum(map(sum,fr))>=12 and sum(x>y for x,y in fr)>=2
        output.append([raw,proper])
    return output

def detail(t,rec,fit,mode):
    true=[[rec['names'][c+str(i)] for i in range(3)] for c in 'AB']
    chosen=[fit['roles'][:3],fit['roles'][3:]]
    exact=list(map(set,chosen))==list(map(set,true))
    visible=len(set(chain.from_iterable(true))&set(x for i in TRAIN for x in t[i][24:]))
    oracle=support(t,true)
    law,signs=pair_law(t,rec['plans'],chosen)
    truth_law=law if exact else pair_law(t,rec['plans'],true)[0]
    assert visible==6 or not exact
    return dict(visible=visible,exact=exact,call=fit['call'],admit=fit['admit'],fit=summary(fit['fr']),
                oracle=summary(oracle),true_fr=oracle,chosen=fit['roles'],true=true,
                law=law,oracle_law=truth_law,group=group_laws(signs))

def totals(rows):
    out=Counter()
    for r in rows:
        o=r['oracle']
        out['visible']+=r['visible']==6
        out['exact']+=r['exact']
        out['supported']+=r['exact'] and r['call']
        out['calls']+=r['call']
        out['exposed']+=o['N']>=12
        out['enough_signs']+=o['active']>=5
        out['tail']+=o['rank']<=3
        out['oracle']+=o['passed']
        out['ceiling']+=o['passed'] and r['visible']==6
        out['visible_tail']+=r['visible']==6 and o['rank']<=3
        out['no_floor']+=r['exact'] and r['fit']['rank']<=3
        out['swap_oracle']+=20*r['oracle_law']['rank']<=r['oracle_law']['denom']
        out['swap']+=20*r['law']['rank']<=r['law']['denom']
        out['pair_rate']+=r['law']['size']/r['law']['denom']/len(rows)
        for k,div,name in [(0,64,'body'),(1,8,'paired'),(2,480,'singlelink')]:
            values=r['group'][k:] if k==2 else r['group'][k:k+1]
            for f in [0,1]:
                out[name+('_cal' if f else '_raw')]+=sum(v[f] for v in values)/div/len(rows)
    return dict(out)

def main():
    start=time.monotonic()
    assert load(R/'seal.json')['outputs']==sha(G/'fits.json')
    data=load(G/'flat.json')
    obs=load(G/'fits.json')
    key=load(G/'key.json')
    summaries={}
    groups=defaultdict(list)
    calls=defaultdict(list)
    rows={}
    compact=[]
    for idx,((tag,mode,profile,arm),t,record) in enumerate(zip(key['index'],data,obs)):
        rec=key['records'][tag]
        k=1 if profile=='clean' else 2
        fit=record[k]
        cohort='.'.join([tag[:2],mode,profile])
        calls[cohort,arm].append(fit['call'])
        if profile=='omit' and arm=='plant':
            calls[cohort,'intact_fit'].append(record[1]['call'])
        compact.append([tag,mode,profile,arm,k,record[0],fit['menu'],fit['admit'],fit['matched'],
                        fit['unused'],fit['roles'],fit['fr'],fit['p'],fit['g'],int(fit['call'])])
        if arm!='plant':continue
        row=detail(t,rec,fit,mode)
        groups[cohort].append(row)
        rows[tag+'.'+mode+'.'+profile]=row
    for cohort,group in sorted(groups.items()):
        assert len(group)==24
        out=totals(group)
        out['arms']={a:sum(v) for (c,a),v in calls.items() if c==cohort}
        summaries[cohort]=out
        print(cohort,*(out[x] for x in ('visible','exact','exposed','tail','oracle','ceiling','supported','no_floor','swap_oracle')),out['arms'],flush=True)
    for name,obj in [('plant',rows),('tickets',sorted(compact)),('totals',summaries)]:
        (R/(name+'.json')).write_text(json.dumps(obj,separators=(',',':'),sort_keys=True)+'\n')
    print(time.monotonic()-start)
if __name__=='__main__':main()
