from screen525 import *
if __name__=='__main__':
    start=time.perf_counter()
    res={}
    N=32768
    for lang in s.BOOK:
        b=s.Book(lang)
        tally=[[0,0,0],[0,0,0]]
        for i in range(N):
            r=rng(lang+'return',i)
            info,seq=b.draw(r)
            key,packets=s.encode(b,r,seq)
            for j,p in enumerate(packets):
                if any(x==y for v in p for x,y in zip(v,v[2:])):
                    tally[1][j]+=1
                    if any(x==y for _,v in segments(p) for x,y in zip(v,v[2:])):
                        tally[0][j]+=1
        print(lang,tally,flush=True)
        for tag,h in zip(['A','full'],tally):res[lang+tag]=h
    res['seconds']=time.perf_counter()-start
    (OUT/'simulate.json').write_text(json.dumps(res)+'\n')
    law=json.loads((OUT/'returns.json').read_text())
    for k,h in res.items():
        if k=='seconds':continue
        w,d,l,u=law[k]
        for x,(a,b) in zip(h,[(w,w),(d,d),(l,u)]):
            p=min(max(.5,a),b)
            tol=5*math.sqrt(p*(1-p)/N)+2/N
            assert a-tol<=x/N<=b+tol
