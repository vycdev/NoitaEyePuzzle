"""Full packets with one deliberately wrong copy at the final shared clock."""
from base import *

def violations(ev,book,a):
    req=defaultdict(list)
    for g,y,t in ev:
        b=book[a[g]:]+book[:a[g]]
        req[t].append((b.count(b[y]),b[:y].count(b[y])))
    bad=[]
    for t,items in req.items():
        for (m,j),(n,k) in itertools.combinations(items,2):
            assert m!=n or j==k
            if (j-k)%math.gcd(m,n):bad.append((t,m,n))
    return bad

def main():
    start=time.monotonic()
    routes=[Route(route) for route in ('pairs','powers')]
    rows=[]
    for lang,arm in itertools.product((0,1),('literal','free')):
        r=rng(f'factors/{lang}/{arm}')
        txt=M.old.P.kal(lang)
        menu=[(4,2),(9,3)] if lang==0 else [(4,2),(6,3),(10,5),(6,4),(10,6),(10,2)]
        for i in range(12):
            idx,B,f,kind,_,a,N=sample(arm,lang,i,r)
            m,n=menu[i%len(menu)]
            label=W.LANGS[lang]+'/'+W.CHARTS[(i//2+i)%2]+'/'+str(r.randrange(9))
            book=books()[label]
            assert [j for j,L in enumerate(M.old.P.LENS) if L>123]==[4,5]
            ws=[];roots={}
            for j,length in enumerate(M.old.P.LENS):
                z=r.randrange(len(txt)-200)
                letters=list(txt[z:z+length-f])
                if j in (4,5):
                    size=m if j==4 else n
                    letters[123-f]=r.choice([c for c in book if book.count(c)==size])
                else:
                    share=(24 if j<3 else 20)-f+1
                    letters[:share]=roots.setdefault(j//3,letters[:share])
                xs=encode(B,f,book,a,N,letters)
                w=[W.C0[j],66,5][:f]+xs
                assert verify(B,f,book,a,N,w)==(None,''.join(letters))
                ws.append(w)
            ev,full=M.ranks(ws,B,f)
            assert not violations(ev,book,a)
            g,y,t=full[5][-1];assert t==123-f
            rot=book[a[g]:]+book[:a[g]]
            pool=[h for h,c in enumerate(rot) if c==rot[y]]
            assert len(pool)==n
            next_y=pool[(pool.index(y)+1)%n]
            x=[u for u in B if u!=g][next_y]
            assert x!=ws[5][-1]
            ws[5][-1]=x
            fail,decoded=verify(B,f,book,a,N,ws[5])
            assert fail[0]==t and len(decoded)==t
            wrong,changed=M.ranks(ws,B,f)
            assert set(ev)^set(wrong)=={(g,y,t),(g,next_y,t)}
            errors=violations(wrong,book,a)
            assert errors in ([(t,m,n)],[(t,n,m)])
            checks=[]
            for R in routes:
                before=R.trial(ev,book,turn=a)
                after=R.trial(wrong,book,turn=a)
                assert [before[0],after[0]]==['yes','no']
                checks.append([before,after])
            rows.append([lang,arm,i,idx,f,kind,label,m,n,checks])
    for R in routes:R.close()
    print(len(rows),Counter((r[7],r[8]) for r in rows))
    save('factors',dict(fields='lang arm i deck frame integer book m n two_routes_before_after',
         rows=rows,elapsed=time.monotonic()-start,cpu=[R.cpu for R in routes]))

if __name__=='__main__':main()
