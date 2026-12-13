from variable import *
from collections import defaultdict

def domain(z):
    pool=defaultdict(list)
    for l in range(1,len(z)//2+1):
        where=defaultdict(list)
        for i in range(len(z)-l+1):
            where[bytes(sorted(z[i:i+l]))].append(i)
        for b,pos in where.items():
            for n in range(2,len(pos)+1):
                for starts in combinations(pos,n):
                    if all(j-i>=l for i,j in zip(starts,starts[1:])):
                        pool[n].append((b,starts))
    return pool

def check(z,pool,tags,threshold=12,finish=None):
    occ=defaultdict(list)
    for i,x in enumerate(tags):occ[x].append(i)
    order=[tuple(v) for v in occ.values() if len(v)>1]
    m=len(tags)
    slots={-1:(-1,1),m:(len(z),0)} if finish is None else {}
    used=set()
    def compatible(rows):
        for i,(x,l) in rows.items():
            for j,(y,k) in slots.items():
                if i<j:
                    d=y-x-l-(j-i-1)
                else:d=x-y-k-(i-j-1)
                if d<0 or (abs(i-j)==1 and d):return False
        return True
    options={}
    for key in order:
        options[key]=[]
        for b,starts in pool[len(key)]:
            if any(y-x-len(b)<j-i-1 or (j-i==1 and y-x!=len(b))
                   for i,j,x,y in zip(key,key[1:],starts,starts[1:])):continue
            rows={i:(x,len(b)) for i,x in zip(key,starts)}
            if compatible(rows):options[key].append((b,rows))
        if not options[key]:return False
    order.sort(key=lambda k:len(options[k]))
    suffix=[0]*(len(order)+1)
    for i in reversed(range(len(order))):
        suffix[i]=suffix[i+1]+(len(order[i])-1)*max(len(b) for b,_ in options[order[i]])
    def dfs(i,r):
        if r+suffix[i]<threshold:return False
        if i==len(order):return True if finish is None else finish(z,slots,used)
        key=order[i]
        for b,rows in options[key]:
            if b in used or not compatible(rows):continue
            slots.update(rows)
            used.add(b)
            if dfs(i+1,r+(len(key)-1)*len(b)):return True
            used.remove(b)
            for k in rows:del slots[k]
        return False
    return dfs(0,0)

def run():
    start=perf_counter()
    _,eye,_=eyes()
    data=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        totals,sizes,keys,windows=b.windows()
        for t,win in enumerate(windows):
            a,p=divmod(t,9)
            cap=independent(eye[p])[0]
            z=eye[p]
            pool=domain(z)
            seen={}
            eligible=passes=0
            freq_bound=lru_cache(None)(lambda f:replay_bound(f,cap))
            for i,j,tags,freq in patterns((keys[a],win)):
                if freq_bound(freq)<12:continue
                eligible+=1
                code=bytes(ids(tags))
                if code not in seen:seen[code]=check(z,pool,tags)
                passes+=seen[code]
            data.append([eligible,passes])
            print(lang,t,eligible,passes,perf_counter()-start,flush=True)
    save('ordered_replay.json',dict(data=data,seconds=perf_counter()-start))
if __name__=='__main__':run()
