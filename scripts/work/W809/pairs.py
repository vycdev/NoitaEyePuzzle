"""Small-group upper examples, checked by literal list replay only in memory."""
from domain import C,W,L,rng,old,packets,tape,trace,save,GEN,OUT,turns
from decide import valid
from collections import Counter
import itertools,time,subprocess

def main():
    start=time.monotonic()
    p=subprocess.Popen([GEN/'pairs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    total=Counter()
    def trial(ev,dr,l,top=6,bottom=3,n=82,tag='control',cap=.1):
        assert total[tag]+cap<=(7 if tag=='eye' else 16)
        lines=[f'{n} {l} {len(ev)} {top} {bottom} {cap}']
        lines.extend(f'{x} {y} {dr[t]}' for x,y,t in ev)
        p.stdin.write('\n'.join(lines)+'\n');p.stdin.flush()
        out=p.stdout.readline().split()
        k,caps,trials=map(int,out[:3])
        total[tag]+=float(out[3])
        if k:
            w=list(map(int,out[4:4+l]));sites=list(map(int,out[4+l:]))
            assert len(set(sites))==len(sites)==2*k and w[0]==0
            book=list(range(n))
            for a,b in zip(sites[::2],sites[1::2]):book[b]=book[a]
            assert len(set(book))==n-k
            assert all(valid(ev,dr,s,w,book) for s in 'RF')
        return [k,caps,trials,float(out[3])]
    r=rng('pair/tiny')
    stats=Counter()
    for j in range(120):
        n=4+j%3;l=2+(j//3)%2
        dr=tape(j%3)
        ev=[(r.randrange(n+1),r.randrange(n),r.randrange(7)) for _ in range(r.randint(1,21))]
        aim=1+r.randrange(n//2)
        cnt=0
        for book in old.partitions(n):
            if len(set(book))!=n-aim or max(Counter(book).values())>2:continue
            for w in itertools.product(range(n),repeat=l):
                stats['products']+=1
                cnt+=valid(ev,dr,'F',w,book)
        z=trial(ev,dr,l,aim,aim,n)
        assert not z[1] and bool(z[0])==bool(cnt)
        stats['possible' if cnt else 'impossible']+=1
    for j in range(24):
        lang=j//12
        i,f,s=C.SETTINGS[j%12]
        B=old.P.D[L.NAMED[i][0]]
        text=old.P.kal(lang)
        w=[r.randrange(82) for _ in range(8)]
        book=list(range(76))+list(range(6))
        r.shuffle(book)
        alphabet=''.join(c for c,_ in Counter(text).most_common())
        ws=[]
        for h,size in enumerate(old.P.LENS):
            o=r.randrange(len(text)-size)
            letters=[alphabet.index(c) for c in text[o:o+size-f]]
            outs=old.encode(B,f,s,book,turns(B,w),tape(i),letters)
            ws.append([W.C0[h],66,5][:f]+outs)
        ev=trace(ws,B,f)
        assert valid(ev,tape(i),s,w,book)
        assert trial(ev,tape(i),8)[0]==6
        stats['plants']+=1
    print(stats,total,flush=True)
    rows=[]
    for name,ws,D in packets():
        tag='eye' if name=='eye' else 'control'
        for i,f in itertools.product(range(3),(1,3)):
            B=D[L.NAMED[i][0]]
            ev=trace(ws,B,f)
            if ev is None:continue
            outcome=trial(ev,tape(i),8,tag=tag,cap=1 if name=='eye' else .11)
            if name=='eye':print(i,f,outcome,flush=True)
            rows.append([name,i,f,*outcome])
    p.stdin.close();assert p.wait()==0
    print(total,flush=True)
    save('pairs',dict(fields='packet stop frame pairs larger_caps trials cpu',practice=stats,
         rows=rows,cpu=total,elapsed=time.monotonic()-start))

if __name__=='__main__':main()
