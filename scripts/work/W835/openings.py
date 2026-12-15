from common import *
import itertools
from two import scripts
from edits import distance

def oracle(d,s,e,w,bank):
    # Tiny length five. Enumerate every complete action sequence, then
    # every naming of the visited readers, followed by ordinary edit DP.
    def walk(deck,state,path,acts):
        i=len(path)
        if i==len(w):
            for names in itertools.permutations(range(3),len(acts)):
                table=dict(zip(acts,names))
                if bytes(table[r] for r in path) in bank:
                    yield {table[r]:(r,h) for r,h in acts.items()}
            return
        r=deck.index(w[i])
        if r==0 or len(acts)==3 and r not in acts:return
        a=list(deck)
        a[0],a[r]=a[r],a[0]
        for h in [acts[r]] if r in acts else (0,1):
            lo,hi=(r,83) if h else (1,r+1)
            part=inputs.replay.shuffled(state,a[lo:hi])
            yield from walk(a[:lo]+part+a[hi:],state*pow(G,hi-lo-1+e,P)%P,path+[r],{**acts,r:h})
    return list(walk(d,s,[],{}))

def run():
    rng=stream('openings')
    cfg=list(settings())
    books=load_books()
    exe=build('openings')
    def item(tag,d,s,e,ws):
        return ' '.join(map(str,[tag,s,e,*d,*ws[0],*ws[1]]))+'\n'
    def execute(data,mode,suffix):
        dest=TMP/f'openings{suffix}{mode}.txt'
        t=time.perf_counter()
        with dest.open('w') as f:
            subprocess.run([exe]+(['reverse'] if mode else []),input=data,cwd=TMP,text=True,
                           check=True,stdout=f,timeout=720)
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
        b=bytes([rng.randrange(2) for _ in range(3)]+[2]+[rng.randrange(2) for _ in range(7)])
        f='mini'+str(i)
        (TMP/f).write_bytes(b)
        key=key_for(rng,3)
        ws=[encode(rng.choices(range(3),k=5),key_for(rng,3) if j and i%2 else key,d,s,e)[0] for j in range(2)]
        bank={bytes(w) for w in itertools.product(range(3),repeat=5)
              if any(distance(w,b[off:off+k])<=2 for off in (0,4) for k in range(3,8))}
        x,y=[oracle(d,s,e,w,bank) for w in ws]
        expect[f]=any(search.combine(a,q)[1]=='ok' for a in x for q in y)
        control+=f'{f} 2 7 1 5 5\n'+item(f,d,s,e,ws)
    for lang,(b,starts,meta) in books.items():
        sep=len(meta['alphabet'])-1
        f=lang+'damaged'
        (TMP/f).write_bytes(b[:starts[7]+64])
        control+=f'{f} {sep} 64 12 24 20\n'
        for i,(tag,d,s,e,_) in enumerate(cfg):
            key=key_for(rng,sep+1)
            ws=[]
            for j,n in enumerate((24,20)):
                a=rng.choice(starts[:8])
                op=['SS','DD','II','ID','SI','DS'][(i+j)%6]
                old=b[a:a+n+op.count('D')-op.count('I')]
                txt=bytearray(old)
                for k,change in enumerate(op):
                    loc=k if i<6 or not k else len(txt)-1
                    if change=='D':del txt[loc]
                    elif change=='S':txt[loc]=(txt[loc]+1)%(sep+1)
                    else:txt.insert(loc,sep)
                assert len(txt)==n and distance(txt,old)<=2
                ws.append(encode(txt,key,d,s,e,True)[0])
            expect[lang+tag]=True
            control+=item(lang+tag,d,s,e,ws)
    scripts_n={n:scripts(n) for n in (5,20,24)}
    tests=[execute(control,mode,'controls')[0] for mode in (0,1)]
    assert tests[0]==tests[1] and {k:bool(v[2]) for k,v in tests[0].items()}==expect
    save('openings_controls',dict(alignments=scripts_n,tiny_pass=sum(expect.values())-24,rows=tests[0]))
    data=''
    for lang,(b,_,meta) in books.items():
        data+=f"{lang} {len(meta['alphabet'])-1} 64 12 24 20\n"
        for tag,d,s,e,ws in settings(eyes()[0]):
            data+=item(lang+'.'+tag,d,s,e,[ws[0][:24],ws[1][:20]])
    (a,t),(b,u)=[execute(data,mode,'full') for mode in (0,1)]
    assert len(a)==24 and a==b
    base=json.loads((OUT/'full.json').read_text())['rows']
    for k,r in a.items():
        assert [r[3],r[6]]==[v['paths'] for v in base['eye.'+k]['levels'][0]['local']]
    save('openings',dict(rows=a,seconds=[t,u]))
if __name__=='__main__':run()
