"""All masked disjoint lengths, plus one-edit upper envelope."""
from screen import *


def expand(x,mask):
    table={}
    for i,j in combinations(range(24,len(x)),2):
        f,b={},{}
        for k in range(min(j-i,len(x)-j)):
            if i+k in mask or j+k in mask:
                break
            a,c=x[i+k],x[j+k]
            if f.setdefault(a,c)!=c or b.setdefault(c,a)!=a:
                break
            table[i,j,k+1]=k+1-len(f)
    return table


def previous(x,mask):
    pre=[]
    last={}
    for i,c in enumerate(x):
        pre.append(i-last.get(c,-1))
        last[c]=i
    out={}
    for w in range(1,len(x)//2+1):
        groups=defaultdict(list)
        for i in range(len(x)-w+1):
            if mask.isdisjoint(range(i,i+w)):
                key=tuple(d if d<=k else 0 for k,d in enumerate(pre[i:i+w]))
                for j in groups[key]:
                    if i-j>=w:
                        out[j,i,w]=w-key.count(0)
                groups[key].append(i)
    return out


def edit(x,g):
    cores={(i+h,j+h) for i,j in g for h in (0,1,3)}
    hits=[]
    for i,j in cores:
        a,b=x[i:i+9],x[j:j+9]
        d=max(9-len(set(a)),9-len(set(b)))
        if d<3:
            continue
        bad=[set((k,l)) for k,l in combinations(range(9),2) if (a[k]==a[l])!=(b[k]==b[l])]
        if not bad:
            continue
        good=set.intersection(*bad)
        check=set()
        for k in range(9):
            u,v=a[:k]+a[k+1:],b[:k]+b[k+1:]
            if canon(u)==canon(v):
                check.add(k)
                if 8-len(set(u))>=2:
                    hits.append((i,j,k,d,8-len(set(u))))
        assert check==good
    return sorted(hits)


def flank(p,i,j,w):
    out=[]
    for k in range(1,7):
        for h in sorted({0,k,k//2,(k+1)//2}):
            if (i-h,j-h) not in geometry(w+k)[1][p]:
                continue
            x=E[p]
            if canon(x[i-h:i-h+w+k])!=canon(x[j-h:j-h+w+k]):
                out.append((k,h,R[p][j-h]-R[p][i-h]))
    return out


def main():
    start=time.monotonic()
    out={}
    peaks=Counter()
    for p,x in enumerate(E):
        rows=expand(x,A[p])
        assert rows==previous(x,A[p])
        summary={}
        hits=[]
        for (i,j,w),d in rows.items():
            r=R[p][j]-R[p][i]
            key=f'{w}/{r}'
            a=summary.setdefault(key,[0,0,0,0])
            a[0]+=1
            a[1]=max(a[1],d)
            a[2]+=int(x[i:i+w]==x[j:j+w])
            a[3]+=int(d>=3)
            peaks[w]=max(peaks[w],d)
            if d>=3:
                hits.append([i,j,w,d,flank(p,i,j,w)])
        e=edit(x,G[p])
        print(PANELS[p],len(rows),max((w for _,_,w in rows),default=0),
              max((w for i,j,w in rows if x[i:i+w]==x[j:j+w]),default=0),
              len(hits),hits[:2],e)
        out[PANELS[p]]=dict(summary=summary,rich=hits,edits=e)
    print(peaks)
    out['seconds']=time.monotonic()-start
    (OUT/'envelope.json').write_text(json.dumps(out,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
