"""Exact W707 decision. No candidate state is returned by either counter."""
import itertools
from common import decks, L, Q, P, G, DM, FB, run, job, save, wires, zpair, unpack


def zero_counts(pair,fb):
    # All starts (no offset restriction) dying for the first time at each step.
    bad=set()
    out=[]
    for i in range(len(pair[0])):
        old=len(bad)
        for z in pair:
            s=0
            for k in z[i::-1]:
                if fb=='mul': s=s*pow(k,-1,P)%P
                else: s=(s-(G if fb=='addG' else 1)*k)%P
                s=s*pow(G,-1,P)%P
            if s: bad.add(s)
        out.append(len(bad)-old)
    return out


def stops(data,rebuilt,bank):
    ans={}
    for (name,(B,start)),fs,code,fb in itertools.product(bank.items(),(1,3),('label','slot'),FB):
        st=[]
        for row,raw in zip(data[:2],rebuilt[:2]):
            s=r=start
            path=[]
            for t in range(fs,50):
                c=row[t]
                u=G*s%P
                v=Q.step(r)
                assert u==v
                tag=(c if code=='label' else B.index(c))+1
                card=raw[t]
                z=1+(card if code=='label' else next(j for j,x in enumerate(B) if x==card))
                path.append((s,u))
                s=L.nxt(u,tag,fb)
                r=Q.advance(v,z,fb)
                assert s==r and s!=0, 'named stop fault'
            st.append(path)
        a,b=st
        assert a[:26-fs]==b[:26-fs]
        result={'fixed_stop':start,'before_c25':a[25-fs][0]}
        for d in DM:
            same=[t for t in range(38,50) if L.dval(a[t-fs][1],d)==L.dval(b[t-fs][1],d)]
            check=[t for t in range(38,50) if Q.drawd(a[t-fs][1],d)==Q.drawd(b[t-fs][1],d)]
            assert same==check
            result[d]=dict(same=same,first_conflict=next((t for t in range(38,50) if t not in same),None))
        ans[f'{name}/c{fs}/{code}/{fb}']=result
    return ans


def layouts(data,bank):
    jobs={}
    for code,B in [('label',None),('D9',bank['D9'][0]),('D',bank['D'][0])]:
        pair=zpair(data,B,code)
        for fb in FB:
            jobs[code+'/'+fb]=job(pair,fb)
    return jobs


def main():
    bank=decks()
    data,rebuilt=wires()
    e,w=data[:2]
    fixed=stops(data,rebuilt,bank)
    first=layouts(data,bank)
    second=layouts(rebuilt,bank)
    assert first==second
    info=dict(lengths=list(map(len,data)),prefix=e[1:25],E1=e[25:37],W1=w[25:37],run=e[37:50],
              after=[e[50],w[50]],stops=fixed)
    save('inputs',info)
    print({k:v for k,v in info.items() if k!='stops'},flush=True)
    stats={}
    for name,row in first.items():
        f,t=run('forward',[row])
        print('forward',name,t,unpack(f[0]),flush=True)
        b,r=run('reverse',[second[name]])
        assert f==b,(name,f,b)
        assert len(f[0])==50
        faults=zero_counts([row[5:30],row[30:]],name.split('/')[1])
        counts=unpack(f[0])
        for v in counts.values():
            assert all(x>=y for x,y in zip(v['through_endpoint'],v['through_end']))
            for field in ('through_endpoint','through_end'):
                a=[v['before_first_update']]+v[field]
                assert all(x>=y>=0 for x,y in zip(a,a[1:]))
        stats[name]=dict(seconds=[t,r],first_faults=faults,legal=P-1-sum(faults),
                         independent_counts_equal=True,**counts)
        print('verified',name,r,flush=True)
    save('census',stats)


if __name__=='__main__': main()
