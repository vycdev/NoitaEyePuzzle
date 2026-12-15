from common import *
from openings import oracle,distance
import itertools

def run():
    books=load_books()
    cfg=list(settings())
    rng=stream('split')
    exe=build('split')
    def item(tag,d,s,e,ws):
        return ' '.join(map(str,[tag,s,e,*d,*ws[0],*ws[1]]))+'\n'
    def execute(data,mode,suffix):
        dest=TMP/f'split{suffix}{mode}.txt'
        t=time.perf_counter()
        with dest.open('w') as f:
            subprocess.run([exe]+(['reverse'] if mode else []),input=data,cwd=TMP,text=True,
                           check=True,stdout=f,timeout=600)
        elapsed=time.perf_counter()-t
        out={}
        for line in dest.read_text().splitlines():
            tag,*a=line.split()
            out[tag]=list(map(int,a))
        print(mode,suffix,len(out),elapsed,flush=True)
        return out,elapsed
    control=''
    expect={}
    for i in range(48):
        tag,d,s,e,_=cfg[i%12]
        b=bytes([rng.randrange(2) for _ in range(3)]+[2]+[rng.randrange(2) for _ in range(9)])
        f='splitmini'+str(i)
        (TMP/f).write_bytes(b)
        key=key_for(rng,3)
        ws=[encode(rng.choices(range(3),k=5),key_for(rng,3) if j and i%2 else key,d,s,e)[0] for j in range(2)]
        costs={bytes(w):min(distance(w,b[off:off+k]) for off in (0,4) for k in range(1,10))
               for w in itertools.product(range(3),repeat=5)}
        for j in [0,1]:
            x,y=[oracle(d,s,e,w,{v for v in costs if costs[v]<=k}) for w,k in zip(ws,(j,4-j))]
            expect[f+'.'+str(j)]=any(search.combine(a,q)[1]=='ok' for a in x for q in y)
        control+=f'{f} 2 9 1 5 5\n'+item(f,d,s,e,ws)
    for lang,(b,starts,meta) in books.items():
        sep=len(meta['alphabet'])-1
        f=lang+'asymmetric'
        (TMP/f).write_bytes(b[:starts[7]+64])
        for order in [0,1]:
            u,v=(20,24) if order else (24,20)
            control+=f'{f} {sep} 64 12 {u} {v}\n'
            for i,(tag,d,s,e,_) in enumerate(cfg):
                key=key_for(rng,sep+1)
                ws=[]
                for j,n in enumerate((u,v)):
                    a=rng.choice(starts[:8])
                    count=(4-i%2) if j else i%2
                    edits=['S','I','D','SID'][i%4]*4
                    op=edits[:count]
                    old=b[a:a+n+op.count('D')-op.count('I')]
                    txt=bytearray(old)
                    for k,change in enumerate(op):
                        loc=0 if k==0 else len(txt)-1 if k==1 else rng.randrange(len(txt))
                        if change=='D':del txt[loc]
                        elif change=='S':txt[loc]=(txt[loc]+1)%(sep+1)
                        else:txt.insert(loc,sep)
                    assert len(txt)==n and distance(txt,old)<=count
                    ws.append(encode(txt,key,d,s,e,True)[0])
                label=lang+tag+str(order)
                expect[label+'.'+str(i%2)]=True
                control+=item(label,d,s,e,ws)
    tests=[execute(control,mode,'controls')[0] for mode in (0,1)]
    for k,target in expect.items():
        assert all(bool(r[k][-1])==target for r in tests),(k,target,tests[0][k],tests[1][k])
    save('split_controls',dict(tiny_pass=sum(expect.values())-48,rows=tests[0]))
    data=''
    for lang,(b,_,meta) in books.items():
        for order in [0,1]:
            u,v=(20,24) if order else (24,20)
            data+=f"{lang} {len(meta['alphabet'])-1} 64 12 {u} {v}\n"
            for tag,d,s,e,ws in settings(eyes()[0]):
                data+=item(lang+'.'+tag+'.'+str(order),d,s,e,[ws[order][:u],ws[1-order][:v]])
    (a,t),(b,u)=[execute(data,mode,'full') for mode in (0,1)]
    assert len(a)==96 and a.keys()==b.keys()
    base=json.loads((OUT/'full.json').read_text())['rows']
    for k,r in a.items():
        cell,order,j=k.rsplit('.',2)
        assert r[0]==base['eye.'+cell]['levels'][0]['local'][int(order)]['paths']
        assert r[:8]==b[k][:8] and r[-1]==b[k][-1]
        r.extend(b[k][8:10])
    save('split',dict(rows=a,seconds=[t,u]))
if __name__=='__main__':run()
