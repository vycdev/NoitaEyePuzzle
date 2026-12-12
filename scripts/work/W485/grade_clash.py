from clash import *
from math import comb
from fractions import Fraction

def tally(count,row,text):
    i,x,j,y,u,a,v,b,d,depth,ori,inside,h,k,p,q,r,t=row
    assert (i,j,y-x)==(u,v,b-a) and x<a
    assert ori==(p<q)-(p>q) and inside==(r<t)-(r>t)
    assert depth==(((h<k)-(h>k)) or d)
    left,right=int(text[i][x]!=text[j][y]),int(text[i][a]!=text[j][b])
    count['cases']+=1
    count['bad'+str(left+right)]+=1
    count['double_cut']+=d==0
    def hit(z): return left if z>0 else right if z<0 else (left+right)/2
    count['direct']+=hit(d)
    count['depth']+=hit(depth)
    for label,z in [('original',ori),('interior',inside)]:
        count[label+'/including_deferral']+=hit(z or d)
        if not z:
            count[label+'/deferred_wrong']+=1-hit(d)
            continue
        count[label+'/warn']+=1
        count[label+'/bad'+str(left+right)]+=1
        count[label+'/hit']+=hit(z)
        for base,y0 in [('direct',d),('depth',depth)]:
            k=label+'/'+base
            count[k]+=hit(y0)
            count[k+'/wins']+=hit(z)>hit(y0)
            count[k+'/losses']+=hit(z)<hit(y0)

def main():
    start=time.monotonic()
    books=bands()
    paths=[WORK/f'clash{h}.json' for h in range(2)]
    for h,p in enumerate(paths):
        assert sha256(p.read_bytes()).hexdigest()==read(OUT/f'clash_seal{h}.json')['rank']['sha256']
    stats=defaultdict(Counter)
    n=0
    for p in paths:
        for master,t,events in read(p):
            assert master==BASE+80000+n
            n+=1
            if not events: continue
            idx=master-BASE-80000
            lang=['EN','FI'][idx%2]
            base,_=s.tree_source(books[idx%4],s.derive(master,'source'),'P')
            text=s.graph_copy(base,s.FULL)
            for e in events: tally(stats[lang+'/all'],e,text)
            tally(stats[lang+'/first'],events[0],text)
    tails={}
    for lang in ['EN','FI']:
        c=stats[lang+'/first']
        for label in ('original','interior'):
            for base in ('direct','depth'):
                k=label+'/'+base
                a,b=c[k+'/wins'],c[k+'/losses']
                tails[lang+'/'+k]=Fraction(sum(comb(a+b,i) for i in range(a,a+b+1)),2**(a+b))
    adj={}
    prev=0
    for i,k in enumerate(sorted(tails,key=tails.get)):
        prev=adj[k]=min(1,max(prev,float(tails[k]*(len(tails)-i))))
    save(OUT/'clash.json',dict(n=n,stats=stats,raw={k:float(v) for k,v in tails.items()},
                               holm=adj,seconds=time.monotonic()-start))
    print(n,adj)
    for l in ['EN','FI']: print(l,stats[l+'/first'])
if __name__=='__main__': main()
