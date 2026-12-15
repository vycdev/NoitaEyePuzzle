"""Portable integer certificates. No grouping or permutation is serialized."""
from decision import *
import os


def build():
    src=Path('scripts/work/W820')
    tmp=GEN/'emit.cpp'
    text=(src/'whole.cpp').read_text()
    def inject(marker,addition):
        nonlocal text
        assert text.count(marker)==1
        text=text.replace(marker,addition+marker)
    inject('            ++proofs;', '''            cout<<0<<' ';
            for(int t=0;t<p.n;t++)cout<<v[t]<<' ';
''')
    inject('        for(bool keep:{true,false})','''        cout<<1<<' '<<x<<' '<<k<<' ';
''')
    inject('        cout<<w.nodes','''        cout<<-2<<' ';
''')
    tmp.write_text(text)
    env=dict(os.environ,TMPDIR=str(GEN.absolute()),CLANG_MODULE_CACHE_PATH=str((GEN/'modules').absolute()))
    subprocess.run(['clang++','-std=c++17','-Wall','-O3','-I'+str(src),str(tmp),'-o',str(GEN/'emit')],env=env,check=True)
    tmp.unlink()


def cases():
    targets={}
    for k,v in json.load((OUT/'joint.json').open())['packets']['eyes']['results'].items():
        if v[4]==-1:
            key,a=k.split('/')
            targets[f'{a}/83/{key}']=True
    for k,v in json.load((OUT/'edge1.json').open())['packets']['eyes']['results'].items():
        if v[-1][0]=='whole' and v[-1][1][4]==0:targets[k]=True
    assert len(targets)==10
    pid,d,msgs=next(packets())
    for name in targets:
        a,q,key=name.split('/')
        i,rule,mode=next(s for s in MENU if label(s)==key)
        base,stop=PAIRS[i]
        ev=alternate(d[base],rule,msgs,stop)
        yield name,(N,P,mode,int(q),83-int(a),ev)


def export():
    build()
    start=cpu()
    out={}
    for k,case in cases():
        for rows in (4,1,2,6):
            data=f'{rows} 600 20000000 60 '+wire(*case)
            line=subprocess.run([str(GEN/'emit')],input=data,text=True,stdout=subprocess.PIPE,check=True).stdout
            values=list(map(int,line.split()))
            marker=len(values)-9
            assert values[marker]==-2
            if values[marker+5]!=0:continue
            out[k]=dict(rows=rows,tree=values[:marker])
            break
        print(k,len(out.get(k,{}).get('tree',[])),flush=True)
        if cpu()-start>110:break
    path=GEN/'proposed.json'
    path.write_text(json.dumps(dict(generation_cpu=cpu()-start,cases=out)))
    return path


def verify_tree(case,tree):
    n,p,mode,q,L,ev=case
    A=n-L+1
    D=1000082
    _,graphs_by_size=graphs([case])[0]
    masks={m:sum(1<<x for x in adj) for m,adj in graphs_by_size.items()}
    codes=iter(tree)
    stats=c.Counter()

    def branch():
        if next(codes):
            r,m=next(codes),next(codes)
            assert 0<=r<n and 2<=m<=L
            snapshot=masks.copy()
            for size in masks:
                if size!=m:masks[size]&=~(1<<r)
            branch()
            masks.update(snapshot)
            masks[m]&=~(1<<r)
            branch()
            masks.update(snapshot)
            return
        stats['leaves']+=1
        weight=list(it.islice(codes,n))
        assert len(weight)==n and max(weight)<=D and sum(weight)>A*D
        # A clique takes at most one vertex from each independent class.
        # Cover in decreasing weight, with whole classes removed together.
        order=sorted(range(n),key=lambda x:-weight[x])
        priority={r:i for i,r in enumerate(order)}
        def check(pool,need,cap):
            stats['calls']+=1
            if need==0:
                assert cap>=0
                return
            if pop(pool)<need:return
            top=0
            unused=pool
            for _ in range(need):
                if not unused:return
                layer=unused
                added=False
                for x in order:
                    if layer>>x&1:
                        if not added:
                            top+=weight[x];added=True
                        unused^=1<<x
                        layer&=~adj[x]
            if top<=cap:return
            x=min(members(pool),key=priority.get)
            rest=pool^(1<<x)
            check(rest&adj[x],need-1,cap-weight[x])
            check(rest,need,cap)
        for size,adj in graphs_by_size.items():
            check(masks[size],size,D)
    branch()
    assert next(codes,None) is None
    return stats


def replay(path):
    start=cpu()
    data=json.load(path.open())
    for name,case in cases():
        if name in data['cases']:
            row=data['cases'][name]
            counts=verify_tree(case,row['tree'])
            print(name,counts,flush=True)
            if path.parent==OUT:assert row['check']==counts
            row['check']=counts
    data['check_cpu']=cpu()-start
    if path.parent!=OUT:save('proofs',data)


if __name__=='__main__':
    replay(export() if len(sys.argv)==1 else OUT/'proofs.json')
