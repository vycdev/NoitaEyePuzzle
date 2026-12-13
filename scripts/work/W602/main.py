from common import *
from functools import lru_cache
from time import perf_counter
from bisect import bisect_right

def direct(z,words,ana):
    tags=[''.join(sorted(x)) if ana else x for x in words]
    counts=Counter(tags)
    if sum(c>=2 for c in counts.values())<3 or sum(len(k)*(v-1) for k,v in counts.items())<12:
        return False
    a=0
    bags=[]
    for w in words:
        bags.append(sorted(z[a:a+len(w)]))
        a+=len(w)
    assert a==len(z)
    return all((tags[i]==tags[j])==(bags[i]==bags[j]) for i in range(len(words)) for j in range(i))

def plant(b,windows,head,case):
    rand=rng('plant',case)
    pos,neg,coords=[],[],[]
    for p,w in enumerate(W):
        while True:
            i,j,_=rand.choice(windows[p])
            words=b.words[i:j]
            if ids(words)!=ids([''.join(sorted(x)) for x in words]):continue
            bank={}
            z=[]
            changes=[]
            for x in words:
                if x not in bank:
                    # Unique signs within a word suffice for a legal plant.
                    while True:
                        bag=tuple(sorted(rand.sample(range(83),len(x))))
                        if bag not in bank.values():break
                    bank[x]=bag
                else:changes.extend(range(len(z),len(z)+len(x)))
                bag=list(bank[x])
                prev=z[-1] if z else head
                if len(bag)==1 and bag[0]==prev:break
                while True:
                    rand.shuffle(bag)
                    if bag[0]!=prev:break
                z+=bag
            if len(z)==w:break
        assert legal(head,z)
        bad=z.copy()
        at=rand.choice(changes)
        bad[at]=rand.choice(sorted(set(range(83))-set(z[max(0,at-1):at+2])))
        assert legal(head,bad)
        for ana in [False,True]:
            assert direct(z,words,ana) and not direct(bad,words,ana)
        pos.append(bytes(z))
        neg.append(bytes(bad))
        r=bisect_right(b.ends,i)
        coords.append([r+1,i-([0]+b.ends)[r],j-i,at,z[at],bad[at]])
    return pos,neg,coords

def permute(packet,head,rand):
    ret=[]
    for z in packet:
        a=list(z)
        while True:
            rand.shuffle(a)
            if legal(head,a):break
        ret.append(bytes(a))
    return ret

def index(zs):
    w=len(zs[0])
    stride=(len(zs)+63)//64
    bits=(c.c_uint64*(21*w*w*stride))()
    fn=c.CDLL(str(TMP/'qualify.dylib')).index_wire
    fn.restype=None
    fn(len(zs),w,stride,b''.join(zs),bits)
    raw=memoryview(bits).cast('B')
    @lru_cache(None)
    def lookup(f):
        l,r=divmod(f,136**2)
        a,b=divmod(r,136)
        assert 1<=l<=20 and a+l<=b and b+l<=w
        k=((l*w+a)*w+b)*stride*8
        return int.from_bytes(raw[k:k+8*stride],'little')
    return lookup

def scanner(zs):
    lookup=index(zs)
    @lru_cache(32768)
    def match(sizes,pattern):
        seen={}
        starts=[]
        mask=None
        i=0
        for l,x in zip(sizes,pattern):
            if x in seen:
                v=lookup((l*136+seen[x])*136+i)
                mask=v if mask is None else mask&v
                if not mask:return 0
            else:
                seen[x]=i
                starts.append((l,i))
            i+=l
        for h,(l,i) in enumerate(starts):
            for m,j in starts[:h]:
                if l==m:
                    mask&=~lookup((l*136+j)*136+i)
                    if not mask:return 0
        return mask
    def scan(sizes,keys,windows,counts):
        for i,j,f in windows:
            if not lookup(f):continue
            mask=match(bytes(sizes[i:j]),bytes(ids(keys[i:j])))
            while mask:
                bit=mask&-mask
                counts[bit.bit_length()-1]+=1
                mask-=bit
    return scan,match

def score(counts):
    return [sum(x>0 for x in counts),sum(counts)]

def main():
    start=perf_counter()
    head,eye,pins=eyes()
    books=[Book(verse(l)) for l in BOOKS]
    base=[b.windows() for b in books]
    packets=[eye]
    plants=[]
    for i in range(24):
        a,b,meta=plant(books[i%2],base[i%2][-1],head,i)
        packets.extend([a,b])
        plants.append(meta)
    save('plants.json',plants)
    allz=packets.copy()
    for r in range(199):
        rand=rng('N',r)
        allz.extend(permute(z,head,rand) for z in packets)
    hits=[[[0]*9 for _ in range(4)] for _ in allz]
    for p in range(9):
        scan,cache=scanner([z[p] for z in allz])
        for h,(_,sizes,keys,windows) in enumerate(base):
            for a in range(2):
                counts=[0]*len(allz)
                scan(sizes,keys[a],windows[9*a+p],counts)
                for q,v in enumerate(counts):hits[q][h*2+a][p]=v
        print('N',p,cache.cache_info(),perf_counter()-start,flush=True)
        del scan,cache
    assert all(hits[1+2*i][2*(i%2)+a][p] for i in range(24) for a in range(2) for p in range(9))
    save('observed.json',hits[:49])
    scans=[scanner(z) for z in zip(*packets)]
    sh=[]
    avail=[]
    for r in range(199):
        rand=rng('words',r)
        row=[[[0]*9 for _ in range(4)] for _ in packets]
        av=[]
        for h,b in enumerate(books):
            totals,sizes,keys,windows=b.windows(rand)
            av.append([totals,list(map(len,windows))])
            for t,win in enumerate(windows):
                a,p=divmod(t,9)
                counts=[0]*len(packets)
                scans[p][0](sizes,keys[a],win,counts)
                for q,v in enumerate(counts):row[q][h*2+a][p]=v
        sh.extend(row)
        avail.append(av)
        if r%25==0:print('words',r,perf_counter()-start,flush=True)
    save('availability.json',avail)
    cal=[]
    for arm,table in [('N',hits[49:]),('words',sh)]:
        save(arm+'.json',[[score(v) for v in x] for x in table])
    for q in range(49):
        cells=[]
        for t in range(4):
            s=score(hits[q][t])
            tails=[[1+sum(score(x[t])[j]>=s[j] for x in table[q::49]) for j in range(2)] for table in (hits[49:],sh)]
            cells.append(dict(score=s,tails=tails,p=max(x[1] for x in tails)/200,call=False))
        for k,cell in enumerate(sorted(cells,key=lambda x:x['p'])):
            if cell['p']>.05/(4-k):break
            cell['call']=cell['score'][0]==9
        cal.append(cells)
    save('calibration.json',cal)
    pins.update({p.name:sha256(p.read_bytes()).hexdigest() for p in BOOKS.values()})
    save('summary.json',dict(pins=pins,head=head,widths=W,source=[[x[0],list(map(len,x[-1]))] for x in base],
        cache=[list(f.cache_info()) for _,f in scans],seconds=perf_counter()-start))
    print(cal[0],[[sum(cal[2*i+k][2*(i%2)+a]['call'] for i in range(24)) for k in (1,2)] for a in range(2)])

if __name__=='__main__':main()
