from common import *
import itertools

def item(tag,d,s,e,w):
    return ' '.join(map(str,[tag,s,e,*d,*w]))+'\n'

def solve(name,exe,rows,books,lo,hi,first,upto,n):
    data=f'{len(rows)} {n} {lo} {hi}\n'+''.join(rows)+' '.join(books)+f' {first} {upto}\n'
    t=time.perf_counter()
    with (TMP/(name+'.txt')).open('w') as f,(TMP/(name+'.log')).open('w') as g:
        subprocess.run([exe],cwd=TMP,input=data,text=True,stdout=f,stderr=g,timeout=1850,check=True)
    records={}
    for line in (TMP/(name+'.txt')).read_text().splitlines():
        a,k,tag,*r=line.split()
        records[int(a),int(k),tag]=list(map(int,r))
    return records,time.perf_counter()-t

def tiny(exe,books):
    for lang,(b,starts,meta) in books.items():
        (TMP/(lang+'short')).write_bytes(b[:150])
    rng=stream('wordtiny')
    tests=list(settings())[:4]
    rows=[]
    ref={}
    for tag,d,s,e,_ in tests:
        # Enumerate literal end strings on six events and filter every
        # retained source alignment directly.
        wire=encode([0,1,2,1,3,4],key_for(rng,5),d,s,e,True)[0]
        rows.append(item(tag,d,s,e,wire))
        paths=[]
        for acts in itertools.product((0,1),repeat=5):
            seen={}
            ranks=[]
            state=s
            cards=list(d)
            for x,side in zip(wire,acts+(None,)):
                r=cards.index(x)
                if not r:break
                if side is None:
                    paths.append(bytes(ranks+[r]))
                    break
                if seen.setdefault(r,side)!=side:break
                ranks.append(r)
                cards[0],cards[r]=cards[r],cards[0]
                lo,hi=(r,83) if side else (1,r+1)
                cards[lo:hi]=inputs.replay.shuffled(state,cards[lo:hi])
                state=state*pow(G,hi-lo-1+e,P)%P
        for a in range(6):
            for k in range(9):
                out=[]
                for b,starts,meta in books.values():
                    b=b[:150]
                    blank=len(meta['alphabet'])-1
                    bank=set()
                    for i in starts:
                        if i+64>len(b):break
                        if i+a not in starts[:150]:continue
                        j=b.find(bytes([blank]),i+a)
                        if j<0:continue
                        for z in [0,1]:
                            rest=b[i:i+a]+b[j+z:]
                            if len(rest)+k>=64:
                                bank.add(search.pattern(rest[:6-min(6-a,k)]))
                    out.append(sum(search.pattern(path[:a]+path[a+k:]) in bank for path in paths))
                ref[a,k,tag]=out
    res,_=solve('wordsmall',exe,rows,['ENshort','FIshort'],0,5,0,8,6)
    assert len(res)==len(ref)
    for k,r in res.items():assert [r[4],r[7]]==ref[k],(k,r,ref[k])
    return len(res)

def controls(exe,books):
    rng=stream('word')
    cfg=list(settings())
    count=0
    for lang,(b,starts,meta) in books.items():
        (TMP/(lang+'short')).write_bytes(b[:1000])
    for j,k in enumerate([0,3,8]):
        rows=[]
        expected=[]
        for idx,(lang,(b,starts,meta)) in enumerate(books.items()):
            for trial in range(4):
                tag,d,s,e,_=cfg[4*j+trial]
                i=starts[trial+1]
                a=0
                end=starts[trial+2]-(trial%2)
                txt=bytes(rng.choices(range(len(meta['alphabet'])),k=k))+b[end:end+36-k]
                key=key_for(rng,len(meta['alphabet']))
                w=encode(txt,key,d,s,e,True)[0]
                rows.append(item(lang+tag,d,s,e,w))
                expected.append((lang+tag,idx))
        r,_=solve('wordplants'+str(j),exe,rows,['ENshort','FIshort'],a,a,k,k,36)
        for tag,l in expected:
            assert r[a,k,tag][4+3*l]>0
            count+=1
    return count

def run():
    books=load_books()
    exe=build('word')
    t=tiny(exe,books)
    count=controls(exe,books)
    print(t,count,flush=True)
    save('word_controls',dict(tiny=t,plants=count))
    rows=[item(tag+'.'+str(i),d,s,e,w[:36]) for tag,d,s,e,ws in settings(eyes()[0]) for i,w in enumerate(ws)]
    records,elapsed=solve('word',exe,rows,['EN','FI'],0,21,0,8,36)
    groups={}
    for (a,k,tag),r in records.items():
        g=groups.setdefault(tag+'.'+str(k),[0,0,-1,-1,0,0,0])
        g[0]+=r[0]
        g[1]=max(g[1],r[0])
        g[2]=max(g[2],r[3])
        g[3]=max(g[3],r[6])
        g[4]+=r[4]
        g[5]+=r[7]
        g[6]+=1
    print(len(records),elapsed,flush=True)
    save('word',dict(seconds=elapsed,cells=len(records),groups=groups))
if __name__=='__main__':run()
