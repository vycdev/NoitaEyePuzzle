"""Recount alphabet-valid edits by proposing alternative plaintext ranks."""
import json,time
from trial import OUT,books,run,check,A,LENGTHS,MENU,setup,legal


def audit(x,k,fixed,counts,hist):
    y = run(x,k,False,fixed)[0]
    if not legal((66,)+y):
        return
    counts[0]+=1
    seed,s = setup(k)
    a,b,c,d = seed
    fx = k[2]=='x'
    for i,r in enumerate(x):
        block = {y[i],y[i-1] if i else 66}
        if i+1<len(x):
            block.add(y[i+1])
        counts[1]+=83-len(block)
        for u in range(30):
            v = (y[i]+u-r)%83
            if v in block:
                continue
            if not fixed:
                l,m,n,h = b,c,d,(a+d*d+(u if fx else v))%83
                for j in range(i+1,len(y)):
                    w = y[j]
                    z = (w-s*(l+m*n))%83
                    if z>=30:
                        break
                    l,m,n,h = m,n,h,(l+h*h+(z if fx else w))%83
                else:
                    hist[len(x)-1-i]+=1
                    counts[2]+=1
            else:
                hist[len(x)-1-i]+=1
                counts[2]+=1
        if not fixed:
            a,b,c,d = b,c,d,(a+d*d+(r if fx else y[i]))%83


def inspect(x,k,i,w):
    y = run(x,k,False)[0]
    other = y[:i]+(w,)+y[i+1:]
    u = run(other,k)[0]
    assert max(u)<30 and all(legal((66,)+v) for v in [y,other])
    merge = next((j-i for j in range(i,len(y))
                  if run(x[:j+1],k,False)[1]==run(u[:j+1],k,False)[1]),None)
    diffs = [j-i for j in range(i,len(y)) if x[j]!=u[j]]
    if merge is not None:
        while len(x)<135:
            t = next(v for v in range(30) if run(x+(v,),k,False)[0][-1]!=y[-1])
            x,u = x+(t,),u+(t,)
            y,other = run(x,k,False)[0],run(u,k,False)[0]
    assert [j for j in range(len(x)) if y[j]!=other[j]]==[i]
    for src,wire in [(x,y),(u,other)]:
        assert legal((66,)+wire)
        check(src,wire,run(wire,k)[1],k)
    return dict(differences=diffs,merge=merge,length=len(x))


if __name__=='__main__':
    start = time.perf_counter()
    prev = json.loads((OUT/'detect.json').read_text())
    report = {}
    for lang in ['EN','FI']:
        rows = [tuple(map(A.index,s[j*len(s)//9:j*len(s)//9+n-1]))
                for s in books(lang) for j,n in enumerate(LENGTHS)]
        for k in MENU:
            for fixed,r in enumerate(prev[lang+'_'+k]):
                hist,counts = [0]*135,[0]*3
                for x in rows:
                    audit(x,k,fixed,counts,hist)
                assert hist==r['suffix'] and counts==r['counts']
                n,runonum,p,i,w = r['best']
                if not fixed and n>10:
                    report[lang+'_'+k] = inspect(rows[(runonum-1)*9+p],k,i,w)
    report['seconds'] = time.perf_counter()-start
    print(report)
    (OUT/'survivor.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
