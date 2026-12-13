"""Recompute the best local completion after every inclusion, from scratch."""
from star_audit import *

def replay(slack,local,amount,target,budget):
    masks=[(1<<x)|(1<<y) for x,y in pairs]
    blocks=[sum(1<<i for i in ii) for ii,_ in local]
    choices=[sorted((v-min(row.values()),k) for k,v in row.items()) for _,row in local]
    def deficit(known,yes,maxval):
        total=0
        for b,opts in zip(blocks,choices):
            touched=b&known
            if touched:
                val=next((v for v,k in opts if not (k^yes)&touched),10**12)
                total+=val
                if total>maxval:break
        return total
    by=[[] for i in range(83)]
    for row,cost in slack.items():
        if cost>amount:continue
        pos=sum(1<<x for x in row)
        known=sum(1<<i for i,m in enumerate(masks) if m&pos)
        yes=sum(1<<i for i,m in enumerate(masks) if m&pos==m)
        if deficit(known,yes,amount-cost)>amount-cost:continue
        for x in row:by[x].append((cost,pos,known,yes))
    order=sorted(range(83),key=lambda x:len(by[x]))
    counts=Counter()
    def visit(used,known,yes,price,selected):
        counts['nodes']+=1
        if price>amount or deficit(known,yes,amount-price)>amount-price:return
        x=next((j for j in order if not used>>j&1),None)
        if x is None:
            counts['leaves']+=1
            if len(selected)<27:return
            pools=[tuple(i for i in range(83) if pos>>i&1) for pos in selected]
            hit=sum(any(a in r and b in r for r in pools) for a,b in chain(*C))
            exc=sum(min_exceptions(g,[e for i,e in enumerate(edges) if e[0] in g and not yes>>i&1]) for g in groups)
            assert hit<target or exc>budget
            return
        for gap,pos,new,good in by[x]:
            if not used&pos:visit(used|pos,known|new,yes|good,price+gap,selected+[pos])
    visit(0,0,0,0,[])
    return counts

if __name__=='__main__':
    t=time.monotonic()
    out={}
    for b in range(128,135):
        r=json.loads((OUT/'interval.json').read_text())[str(b)]
        w=json.loads((OUT/'bridge.json').read_text())[str(b)][-1]['witness']
        assert stocks(B,w['cover'])==w['cuts']
        check_cover(w['cover'],w['exceptions'])
        assert len(w['exceptions'])<=b
        score=sum(any(x in row and z in row for row in w['cover']) for x,z in chain(*C))
        assert score==w['score']
        slack,local,raw=verify_star('trade',b)
        cap=sum(r['y'])+b*r['penalty']-raw
        assert r['penalty']>=0 and 1+cap//r['scale']==r['upper']>=score
        res={}
        if score<r['upper']:
            res=replay(slack,local,cap-score*r['scale'],score+1,b)
        out[b]=dict(score=score,price=cap,additional=res)
        print(b,score,cap,res,flush=True)
    save('bridge_audit',out)
    print(time.monotonic()-t)
