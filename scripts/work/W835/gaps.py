from common import *

def run():
    books=load_books()
    cfg=list(settings())
    rng=stream('gaps')
    plants=[]
    for l,(lang,(book,starts,meta)) in enumerate(books.items()):
        for j in range(96):
            i=rng.choice(starts[:-10])
            alphabet=len(meta['alphabet'])
            x=bytearray(book[i:i+67])
            # All edits take place in the emitted span, including the endpoints.
            for t,op in zip([0,31,63],('IDS','III','DDD','SSS','DDI','ISI','SDD','IID')[j//12]):
                if op=='I':x.insert(t,rng.randrange(alphabet))
                if op=='D':del x[t]
                if op=='S':x[t]=(x[t]+rng.randrange(1,alphabet))%alphabet
            _,d,s,e,_=cfg[j%12]
            key=key_for(rng,alphabet)
            w,costs=encode(x[:64],key,d,s,e,True)
            # Replay into absolute reader positions.
            cards=list(d)
            readers=[]
            for t,c in enumerate(w):
                r=cards.index(c)
                readers.append(r)
                assert r==key[x[t]]//2
                cards[r],cards[0]=cards[0],cards[r]
                lo,hi=(r,83) if key[x[t]]%2 else (1,r+1)
                cards[lo:hi]=inputs.replay.shuffled(s*pow(G,costs[t],P)%P,cards[lo:hi])
            plants.append([l,i,*readers])
    exe=build('gaps')
    def execute(rows,path):
        data=str(len(plants))+'\n'+''.join(' '.join(map(str,row))+'\n' for row in plants)
        data+=str(len(rows))+'\n'+''.join(' '.join(map(str,row))+'\n' for row in rows)
        with (TMP/path).open('w') as f:
            subprocess.run([exe],cwd=TMP,input=data,text=True,stdout=f,timeout=1199,check=True)
        return (TMP/path).read_text().splitlines()
    control=execute([],'gaps_check.txt')
    assert control[1]=='plants_ok'
    tasks=[[tag+'.'+str(i),s,e,*d,*w] for tag,d,s,e,ws in settings(eyes()[0]) for i,w in enumerate(ws)]
    t=time.perf_counter()
    res=execute(tasks,'gaps.txt')
    assert res[:2]==control
    out={}
    for line in res[2:]:
        k,*a=line.split()
        out[k]=list(map(int,a[:2]))+list(map(float,a[2:4]))+list(map(int,a[4:]))
    save('gaps',dict(tiny=control[0],plants=len(plants),seconds=time.perf_counter()-t,rows=out))
    print(len(out),time.perf_counter()-t)
if __name__=='__main__':run()
