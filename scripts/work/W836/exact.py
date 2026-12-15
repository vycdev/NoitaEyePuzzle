"""Join compatible front sets to exact shared-permutation decisions."""
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from time import process_time
from common import (ROUTES, HERE, GEN, L, base, old, prepare, save, rng, clock, read, fmt, cuts,
                    practice, tiny, check, relax, digest)
from edits import emit
from suffix import cases, finite

TARGETS={'6_1':12,'7_1':12,'12_0':12,'12_1':12,'13_0':12,'13_1':13}


def build():
    os.environ.update(TMPDIR=str(GEN),CLANG_MODULE_CACHE_PATH=str(GEN/'modules'))
    src=(HERE/'suffix.cpp').read_text().split('template<class T> void runSuffix')[0]
    assert src.count('found=front;return true;')==2
    src=src.replace('found=front;return true;', 'return checkOrder(d,K,front);')
    (GEN/'sets.h').write_text(src)
    for side,name in enumerate(ROUTES):
        source=(HERE/(name+'.cpp')).read_text().split('int main()')[0]
        (GEN/('inner-'+name+'.h')).write_text(source)
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-I',str(GEN),'-DASCENDING='+str(1-side),
                        str(HERE/'exact.cpp'),'-o',str(GEN/('exact'+str(side)))],check=True)


def invoke(side,items):
    source=''.join(f'{k} {used} {limit:.8f} {first} '+data for data,k,used,limit,first in items)
    p=subprocess.run([GEN/('exact'+str(side))],input=source,text=True,capture_output=True,check=True)
    lines=p.stdout.splitlines()
    assert len(lines)==len(items)
    for line,(data,k,used,limit,first) in zip(lines,items):
        tag,status,sec,out,inner,n,*fields=line.split()
        assert tag==data.split()[0] and status in ['CAP','NO','YES']
        n=int(n)
        fronts=list(map(int,fields[:n]))
        wit=list(map(int,fields[n:]))
        assert (status=='YES')==bool(wit)
        assert used+int(out)+int(inner)<=5000000
        assert all(bin(z).count('1')==k for z in fronts)
        if wit:
            perm=wit[1:]
            assert (first<0 or first==wit[0]) and sorted(perm)==list(range(len(perm)))
            assert sorted([perm.index(v) for v in range(k,len(perm))])==[perm.index(v) for v in range(k,len(perm))]
            assert sum(1<<perm.index(v) for v in range(k)) in fronts
        rec=dict(tag=tag,k=k,prior=used,status=status,limit=limit,sec=float(sec),
                 outer=int(out),inner=int(inner),tested=n)
        if status=='NO':
            rec['sha']=digest(' '.join(map(str,fronts)).encode())
        yield rec,fronts,wit


def tests():
    t0=process_time()
    start=clock()
    batch=[]
    for kind,c,ys,rule,pre,first in finite():
        if kind!='mixed':
            continue
        i=len(batch)
        k=(i//3)%(c.A+1)
        ks=[cuts(c,tiny.body(y,c.B),rule) for y in ys]
        ok=False
        for order in permutations(range(c.A),k):
            seq=list(order)+[j for j in range(c.A) if j not in order]
            pi=[seq.index(x) for x in range(c.A)]
            if any(relax.feasible(c,ys,ks,b,pi) for b in ([first] if first>=0 else range(c.A+1))):
                ok=True
                break
        batch.append(((fmt(f't{i}',c,ys,ks),k,0,.2,first),c,ys,ks,ok))
        if len(batch)==1200:
            break
    report=dict(tiny=len(batch),yes=sum(b[-1] for b in batch))
    lists={}
    book=base.book('FI30')
    for j in (0,1):
        times=[]
        for (rec,fronts,wit),(_,c,ys,ks,ok) in zip(invoke(j,[b[0] for b in batch]),batch):
            assert rec['status']==('YES' if ok else 'NO'),rec
            if wit:
                check(c,None,ys,ks,wit)
            else:
                assert lists.setdefault(rec['tag'],fronts)==fronts
            times.append(rec['sec'])
        plants=[]
        for key,k in TARGETS.items():
            cid,rule=map(int,key.split('_'))
            c=old.cell(cid)
            other=c.A-k
            r=rng('exact',j,key)
            front=list(range(other,c.A) if j else range(k))
            r.shuffle(front)
            order=front+[x for x in range(c.A) if x not in front]
            pi=[order.index(x) for x in range(c.A)]
            js=practice.patterns(c,r,book)
            rows={}
            first=r.randrange(31)
            w=[emit(c,[base.C0[p],66,5][:c.frame],first,pi,rule,s,rows,r)[0]
               for p,s in enumerate(js)]
            ys=[L.trace(c,v) for v in w]
            ks=[cuts(c,v,rule) for v in w]
            check(c,w,ys,ks,[first]+pi)
            item=(fmt('p'+key,c,ys,ks),k,0,1,-1)
            rec,fronts,wit=next(invoke(j,[item]))
            assert rec['status']=='YES' and len(fronts)==1,rec
            check(c,w,ys,ks,wit)
            plants.append(rec)
        report[str(j)]=dict(tiny_sec=sum(times),practice=plants)
    print(report['tiny'],report['yes'],len(lists),flush=True)
    report.update(start=start,end=clock(),python=process_time()-t0)
    save('exact_tests',report)


def grid(group):
    t0=process_time()
    start=clock()
    assert read('exact_tests')['tiny']==1200
    if group=='eyes':
        assert read('exact_null')['results']
    earlier=read('ladder_'+group)['results']
    roots=[{r['tag']:r['branches'] for r in read('suffix_'+group+str(j))['records']} for j in (0,1)]
    batch=[p for p in cases(group) if p[0].partition(' ')[0].partition('_')[2] in TARGETS]
    cap=300 if group=='eyes' else 30
    spent=[0.,0.]
    results={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i,(data,c,obs,ys,ks) in enumerate(batch):
            tag=data.partition(' ')[0]
            key=tag.partition('_')[2]
            k=TARGETS[key]
            if group=='eyes':
                assert len(earlier[tag])+7==k and all(r['status']=='YES' for r in earlier[tag][-1])
            jobs=[]
            for j in range(2):
                used=roots[j][tag]+sum(v[j]['branches'] for v in earlier[tag])
                limit=(cap-spent[j])/(len(batch)-i)
                assert limit>0
                jobs.append(pool.submit(next,invoke(j,[(data,k,used,limit,-1)])))
            a,b=[f.result() for f in jobs]
            pair=[]
            for j,(rec,sets,wit) in enumerate((a,b)):
                spent[j]+=rec['sec']
                if wit:
                    check(c,obs,ys,ks,wit)
                    rec['physical']=True
                pair.append(rec)
            assert pair[0]['status']==pair[1]['status'] or 'CAP' in [r['status'] for r in pair]
            if all(r['status']=='NO' for r in pair):
                assert a[1]==b[1]
                if group=='eyes':
                    assert len(a[1])>0
            results[tag]=pair
            print(clock(),tag,[(r['status'],r['tested'],r['sec']) for r in pair],flush=True)
            save('exact_'+group,dict(start=start,end=clock(),python=process_time()-t0,budget=cap,
                                     cpu=spent,results=results))
    assert max(spent)<=cap


if __name__=='__main__':
    group=sys.argv[1]
    if group=='build':
        build()
    else:
        prepare(group!='tests')
        if group=='tests':
            tests()
        else:
            grid(group)
