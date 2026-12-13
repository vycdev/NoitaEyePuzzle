from common import *
from anylength import scan
from ordered_replay import domain,check
from time import perf_counter
from math import comb

def fill(z,slots,used):
    # The repeated intervals are fixed. Resolve gaps with fewest
    # compositions first. Each inserted singleton must yield a new bag.
    q=sorted(slots)
    gaps=[]
    for i,j in zip(q,q[1:]):
        x,l=slots[i]
        end=slots[j][0]
        if i+1==j:
            assert end==x+l
            continue
        gaps.append((comb(end-x-l-1,j-i-2),x+l,end,j-i-1))
    gaps.sort()
    def f(i):
        if i==len(gaps):return True
        _,x,end,num=gaps[i]
        def place(start,left):
            for b in range(end if left==1 else start+1,end-left+2):
                k=bytes(sorted(z[start:b]))
                if k in used:continue
                used.add(k)
                good=place(b,left-1) if left>1 else f(i+1)
                used.remove(k)
                if good:return True
            return False
        return place(x,num)
    return f(0)

def run():
    start=perf_counter()
    _,eye,_=eyes()
    records=[]
    failed=[]
    tables=[json.loads((OUT/('frontier_'+x+'.json')).read_text())['data'] for x in ('first','second')]
    assert len(tables[0])==len(tables[1])==18
    books={lang:Book(verse(lang)) for lang in BOOKS}
    for t,u in zip(*tables):
        assert t['witness']==u['witness']
        assert [x[:5]+[x[-1]] for x in t['tests']]==[x[:5]+[x[-1]] for x in u['tests']]
        p=t['panel']
        book=books[t['language']]
        score,mode,direction,r,a,m,cuts=t['witness']
        z=eye[p][::direction]
        words=book.runs[r-1][a:a+m]
        keys=[''.join(sorted(x)) if mode else x for x in words]
        assert len(words)==m==len(cuts)-1
        bags=[Counter(z[x:y]) for x,y in zip(cuts,cuts[1:])]
        assert all(bags) and 0<=cuts[0]<cuts[-1]<=len(z)
        assert all((keys[i]==keys[j])==(bags[i]==bags[j]) for i in range(m) for j in range(i))
        later=[i for i in range(m) if keys[i] in keys[:i]]
        assert sum(cuts[i+1]-cuts[i] for i in later)==score
        mass=sum(len(words[i]) for i in later)
        types=len({keys[i] for i in later})
        assert types>=3 and mass>=12
        records.append([p,score,types,mass,len(later),cuts[-1]-cuts[0],sum(map(len,words))])
        for cut,h,d,*rest,n in t['tests']:
            if cut<=score or n==0:continue
            y=eye[p][::d]
            tags=book.keys[h]
            _,hits=scan(y,book.ends,book.lengths,tags,cut)
            assert len(hits)==n
            for i,j in hits:
                pool=domain(y)
                assert check(y,pool,tags[i:j],cut,lambda *args:True)
                assert not check(y,pool,tags[i:j],cut,fill)
                failed.append([p,cut,h,d,i,j])
                print(failed[-1],perf_counter()-start,flush=True)
    save('frontier_check.json',dict(data=records,failed=failed,seconds=perf_counter()-start))
if __name__=='__main__':run()
