from common import *
from main import direct,scanner,score
from bisect import bisect_right
from time import perf_counter

def candidates(b,windows):
    result=[]
    for p in range(9):
        pool=[]
        for i,j,_ in windows[p]:
            tags=b.keys[0][i:j]
            f=Counter(tags)
            targets=[x for x in f if f[x]==2 and len(b.words[i+tags.index(x)])>=4]
            if not targets or ids(tags)!=ids(b.keys[1][i:j]):continue
            mass=W[p]-sum(b.lengths[i+tags.index(x)] for x in f)
            types=sum(v>=2 for v in f.values())
            assert mass>=12 and types>=3
            pool.append(((mass,types),i,j,targets))
        assert pool
        best=min(r[0] for r in pool)
        result.append([r for r in pool if r[0]==best])
    return result

def plant_hard(b,pool,y,head,rand):
    attempts=0
    while True:
        attempts+=1
        (mass,types),i,j,targets=rand.choice(pool)
        target=rand.choice(targets)
        tags=b.keys[0][i:j]
        lengths=b.lengths[i:j]
        f=Counter(tags)
        pos=list(accumulate([0]+lengths))
        count=Counter(y)
        heavy=rand.choice([x for x in count if count[x]>=4])
        count[heavy]-=4
        light=rand.choice([x for x in count if x!=heavy and count[x]>=3])
        count[light]-=2
        bank={target:[heavy,heavy,light]}
        ok=True
        for x in [target]+sorted((x for x in f if f[x]>1 and x!=target),key=lambda x:-f[x]):
            bag=bank.setdefault(x,[])
            while len(bag)<lengths[tags.index(x)]:
                available=[s for s in count if s not in bag and count[s]-(s==light)>=f[x]]
                if not available:
                    ok=False
                    break
                s=rand.choice(available)
                bag.append(s)
                count[s]-=f[x]
            if not ok:break
        if not ok:continue
        free=list(count.elements())
        for _ in range(40):
            rand.shuffle(free)
            z=[]
            ptr=0
            singles=[]
            for a,x in enumerate(tags):
                l=lengths[a]
                if f[x]==1:
                    singles.append(a)
                    z.extend(free[ptr:ptr+l])
                    ptr+=l
                else:
                    bag=bank[x].copy()
                    rand.shuffle(bag)
                    z+=bag
            if not legal(head,z):continue
            def mapping(seq,setonly=False):
                slices=[seq[a:b] for a,b in zip(pos,pos[1:])]
                return ids([tuple(sorted(set(t) if setonly else t)) for t in slices])
            if mapping(z,True)!=ids(tags):continue
            last=max(k for k,x in enumerate(tags) if x==target)
            choices=[(u,v) for u in range(pos[last],pos[last+1]) if z[u]==heavy
                     for k in singles for v in range(pos[k],pos[k+1]) if z[v]==light]
            rand.shuffle(choices)
            for u,v in choices:
                bad=z.copy()
                bad[u],bad[v]=bad[v],bad[u]
                if not legal(head,bad) or mapping(bad,True)!=ids(tags):continue
                # A converse error keeps all repeated words intact.
                for k in singles:
                    for m in singles:
                        if k==m or lengths[k]!=lengths[m]:continue
                        coll=z.copy()
                        coll[pos[k]:pos[k+1]]=z[pos[m]:pos[m+1]]
                        if not legal(head,coll):continue
                        seq=mapping(coll)
                        assert all(seq[a]==seq[d] for a in range(len(tags)) for d in range(a) if tags[a]==tags[d])
                        assert mapping(z)==ids(tags) and mapping(bad)!=ids(tags)
                        assert Counter(z)==Counter(y)==Counter(bad)
                        assert sorted(z[pos[last]:pos[last+1]])!=sorted(bad[pos[last]:pos[last+1]])
                        assert set(z[pos[last]:pos[last+1]])==set(bad[pos[last]:pos[last+1]])
                        for mode in range(2):
                            assert direct(z,b.words[i:j],mode)
                            assert not direct(bad,b.words[i:j],mode)
                            assert not direct(coll,b.words[i:j],mode)
                        r=bisect_right(b.ends,i)
                        return bytes(z),bytes(bad),bytes(coll),[r+1,i-([0]+b.ends)[r],j-i,mass,types,u,v,k,m,attempts]

def shuffle_book(b,rand):
    rows=[]
    for run in b.runs:
        by={}
        for w in run:by.setdefault(len(w),[]).append(w)
        for k in sorted(by):rand.shuffle(by[k])
        rows.append([by[len(w)].pop() for w in run])
    return rows

def run():
    start=perf_counter()
    head,eye,_=eyes()
    books=[Book(verse(l)) for l in BOOKS]
    base=[b.windows() for b in books]
    pools=[candidates(b,d[3]) for b,d in zip(books,base)]
    packets=[eye]
    meta=[]
    for i in range(24):
        rand=rng('hard',i)
        h=i%2
        pos,neg,coll,info=zip(*(plant_hard(books[h],p,z,head,rand) for p,z in zip(pools[h],eye)))
        packets.extend([pos,neg,coll])
        meta.append(info)
        print(i,perf_counter()-start,flush=True)
    save('hard_plants.json',meta)
    scans=[scanner(z) for z in zip(*packets)]
    test=[]
    out=[]
    avail=[]
    for r in range(-1,199):
        row=[[[0]*9 for _ in range(4)] for _ in packets]
        rand=rng('sameLength',r)
        av=[]
        for h,b in enumerate(books):
            if r<0:totals,sizes,keys,windows=base[h]
            else:
                shuffled=Book(shuffle_book(b,rand))
                totals,sizes,keys,windows=shuffled.windows()
            assert sizes==b.lengths and totals==base[h][0]
            av.append(list(map(len,windows)))
            for t,win in enumerate(windows):
                a,p=divmod(t,9)
                counts=[0]*len(packets)
                scans[p][0](sizes,keys[a],win,counts)
                for q,v in enumerate(counts):row[q][h*2+a][p]=v
        avail.append(av)
        if r<0:
            test=row
            save('hard_observed.json',test)
            assert all(all(row[1+3*i][2*(i%2)+a]) for i in range(24) for a in range(2))
        else:
            out.extend([[score(x) for x in cells] for cells in row])
        if r%20==0:print('null',r,perf_counter()-start,flush=True)
    save('hard_words.json',out)
    n=json.loads((OUT/'N.json').read_text())[::49]
    results=[]
    for q,cells in enumerate(test):
        if q and q%3==0:
            results.append(None)
            continue
        record=[]
        for t,counts in enumerate(cells):
            s=score(counts)
            nums=[1+sum(line[t][1]>=s[1] for line in table) for table in (n,out[q::len(packets)])]
            record.append([s,nums,False])
        for k,v in enumerate(sorted(record,key=lambda r:max(r[1]))):
            if max(v[1])/200>.05/(4-k):break
            v[2]=v[0][0]==9
        results.append(record)
    save('hard.json',dict(data=results,availability=avail,seconds=perf_counter()-start))
    print([[sum(results[1+3*i+k][2*(i%2)+a][2] for i in range(24)) for k in range(2)] for a in range(2)])
if __name__=='__main__':run()
