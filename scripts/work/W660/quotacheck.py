"""Independent threshold proof via ordered token rows and forbidden rank sets."""
from replay import *
from linkcheck import coordinates

def possible(t,x,links,quota,cost):
    rows=[]
    for c in set(t):
        places=[i for i,v in enumerate(t) if v==c]
        options=[]
        for z in {x[k] for k in places}:
            n=sum(x[k]==z for k in places)
            m=sum(t[j]==c and x[j]==z for j in links)
            options.append((n,m,1<<z))
        rows.append(sorted(options,reverse=True))
    rows.sort(key=lambda r:(-max(v[1] for v in r),-r[0][0],len(r)))
    suffix=[(0,0)]
    for row in rows[::-1]:
        a,b=suffix[-1]
        suffix.append((a+row[0][0],b+max(v[1] for v in row)))
    def search(i,used,need,required):
        a,b=suffix[len(rows)-i]
        if need>a or required>b:return False
        if need<=0 and required<=0:return True
        for n,m,mask in rows[i]:
            if mask&used:continue
            if search(i+1,used|mask,need-n,required-m):return True
        return search(i+1,used,need,required)
    return search(0,0,len(t)-cost,quota)

def run():
    t0=time.perf_counter()
    x=csv_rows()
    rec=read()
    report={}
    for arm,entries in json.loads((D/'links.json').read_text()).items():
        if arm=='seconds':continue
        obs=json.loads((D/'quota.json').read_text())[arm]
        base=json.loads((D/'erasure.json').read_text())[arm]['firstPerPair']
        def get(i,j,p,s,q,u):
            _,_,a,c=rec[i];_,_,b,d=rec[j]
            m,n=flag(a)+flag(c),flag(b)+flag(d)
            y=x[p][s:s+len(m)];z=x[q][u:u+len(n)]
            links={l for l,r in coordinates(a,b) if y[l]==z[r] and m[l]==n[r]}
            return m+n,y+z,links
        assert [possible(*get(*v[:6]),0,35) for v in base]==obs['floor']
        winners=[]
        for v in entries['qual']:
            w,y,e=get(*v[:6])
            if possible(w,y,e,12,obs['minimum']):
                assert not possible(w,y,e,12,obs['minimum']-1)
                winners.append(v[:6]+[len(w)])
        assert sorted(winners)==sorted(obs['winners'])
        report[arm]=dict(checked=len(entries['qual']),best=len(winners),bound=obs['minimum'])
    report['seconds']=time.perf_counter()-t0
    print(report)
    (D/'quotacheck.json').write_text(json.dumps(report)+'\n')
if __name__=='__main__':run()
