from replay import *

def ari(h,g):
    keep=h>=0
    a,b=h[keep],g[keep]
    left,right=np.triu_indices(len(a),1)
    x=a[left]==a[right]
    y=b[left]==b[right]
    null=x.mean()*y.mean()
    return ((x&y).mean()-null)/((x.mean()+y.mean())/2-null)

def summarize(sizes,s,p,q):
    ok=min(sizes)>=5
    def endpoint(i):
        a,b=sorted(p[i::2])
        return bool(ok and s[i]>0 and a<=.025 and b<=.05)
    return dict(valid=bool(ok),adj=endpoint(0),count=endpoint(1),
                both=bool(ok and min(s)>0 and max(q)<=.05),s=list(s),p=p)

def report(rows):
    for arm in ('positive','negative'):
        sel=[r for r in rows if r['arm']==arm]
        print(arm,'ARI',np.quantile([r['ari'] for r in sel],[0,.5,1]))
        for typ in ['learned','oracle']:
            vals=[r[typ] for r in sel]
            print(typ,[sum(r[k] for r in vals) for k in ('valid','adj','count','both')],
                  np.median([r['s'] for r in vals],axis=0))

if __name__=='__main__':
    start=time.monotonic()
    rows=[]
    for row in json.loads((OUT/'controls.json').read_text())['rows']:
        arm,i=row['arm'],row['i']
        d=np.load(TMP/f'{arm}-{i}.npz')
        z,h,t=d['z'],d['h'],d['truth']
        u=np.where(h>=0,t,-1).astype('h')
        m=membership(z[0,:6].ravel(),u[0],rng(arm+'-M',i))
        s=direct(z,u)
        p,q=test(s[0],direct(z[:1],m),s[1:])
        rows.append(dict(arm=arm,i=i,ari=ari(h[0],t),
                       learned=summarize(row['sizes'],row['s'],row['p'],row['holm']),
                       oracle=summarize(counts(u[:1])[0,:4],s[0],p,q)))
    report(rows)
    fixed=run(eye(),'fixed',0,protected=True)
    fixed['error']=replay(fixed)
    print(fixed)
    (OUT/'diagnose.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=rows,fixed=fixed))+'\n')
