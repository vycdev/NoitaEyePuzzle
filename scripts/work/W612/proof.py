"""Integer-only independent checker for Follow-up A, no numerical dependencies."""
from check import *
from audit import group_list
from tight import pace

def check_bound(b,c,dual,scale,stock):
    # Grow a connected piece from its smallest vertex. At each step choose the
    # smallest still-required boundary vertex, banning earlier rejected choices.
    neighbor=[set() for _ in range(83)]
    for x,y in c:
        if x!=y:
            neighbor[x].add(y)
            neighbor[y].add(x)
    w=Counter(tuple(sorted((x,y))) for x,y in c if x!=y)
    assert len(dual)==83 and min(dual)>=0 and all(type(y)==int for y in dual)
    assert type(scale)==int and scale>0
    @lru_cache(None)
    def legal(row):
        if legal.cache_info().misses%100==0:pace()
        return all(phases(word,row,2) for word in b)
    def walk(row,banned,front,value,price):
        assert scale*value<=price
        if len(row)==5:return 1
        total=int(len(row)>1)
        while front:
            x=min(front)
            front.remove(x)
            banned.add(x)
            more=tuple(sorted(row+(x,)))
            if stock and (any(not legal(tuple(sorted([x,y]))) for y in row) or not legal(more)):
                continue
            total+=walk(more,banned.copy(),(front|neighbor[x])-banned,
                        value+sum(w[tuple(sorted([x,y]))] for y in row),price+dual[x])
        return total
    size=sum(walk((i,),set(range(i+1)),{a for a in neighbor[i] if a>i},0,0+dual[i])
             for i in range(83))
    return size,sum(dual)//scale+sum(x==y for x,y in c)

def count_possible(w,x,y):
    # Enumerate consumptions on both sides of full decks without ordering assumptions.
    a,b=w.count(x),w.count(y)
    if a<=2 and b<=2:return True
    for i in range(3):
        for j in range(3):
            if i+j==0:continue
            u,v=a-i,b-j
            if min(u,v)>=0 and max(u,v)-2*(min(u,v)//2)<=2:return True
    return False

def verify_pairs(b,c,info):
    parts={i:key for key,lst in info.items() for i in
           ([x[0] for x in lst] if key in ['counts','order'] else lst)}
    assert sorted(parts)==list(range(len(c))) and sum(map(len,info.values()))==len(c)
    for i,(x,y) in enumerate(c):
        key='same' if x==y else ('counts' if not all(count_possible(w,x,y) for w in b)
             else 'order' if not all(phases(w,(x,y),2) for w in b) else 'legal')
        assert key==parts[i]
    for key in ['counts','order']:
        for j,i,word in info[key]:
            assert [x for x in b[i] if x in c[j]]==word
            assert not phases(word,c[j],2)
            assert count_possible(word,*c[j])==(key=='order')

def main():
    b,cores,_=load()
    p=json.loads((OUT/'packing.json').read_text())
    q=json.loads((OUT/'complete.json').read_text())
    assert len(p)==len(q)==19
    sparse=json.loads((OUT/'sparse.json').read_text())['offsets']
    for i,c in enumerate(cores+[list(chain(*cores))]):
        verify_pairs(b,c,p[i]['pair'])
        row=[i+1,len(c)]
        errors=[len(t[i]) if i<18 else sum(map(len,t)) for t in sparse]
        row.extend([min(errors),max(errors)])
        row.extend(map(len,p[i]['pair'].values()))
        for arm in ['stock','size']:
            r=p[i][arm]
            if not r:continue
            m,ub=check_bound(b,c,r['dual'],r['scale'],arm=='stock')
            assert m==r['pieces'] and ub==r['upper']+len(p[i]['pair']['same'])
            witness=q[i][arm]
            pools=witness['cover']
            assert len(pools)==27 and sorted(chain(*pools))==list(range(83))
            assert all(1<=len(pool)<=5 for pool in pools)
            if arm=='stock':assert stocks(b,pools)==witness['cuts']
            actual=sum(any(x in pool and y in pool for pool in pools) for x,y in c)
            assert actual==witness['matches']
            row.extend([actual,ub])
        print(*row,flush=True)
if __name__=='__main__':
    t=time.monotonic()
    main()
    print(time.monotonic()-t)
