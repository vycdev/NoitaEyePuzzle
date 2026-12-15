from common import *
import itertools

def run():
    exe=build('repeat')
    cfg=list(settings())
    rng=stream('repeat')
    books=load_books()
    def task(tag,d,s,e,wire):
        return ' '.join(map(str,[tag,s,e,*d,*wire]))+'\n'
    def packet(f,n,starts,lines):
        return ' '.join(map(str,[f,n,len(starts),len(lines),*starts]))+'\n'+''.join(lines)
    def execute(name,data):
        t=time.perf_counter()
        dest=TMP/(name+'.txt')
        with dest.open('w') as f:
            subprocess.run([exe],cwd=TMP,input=data,text=True,stdout=f,timeout=710,check=True)
        result={}
        for line in dest.read_text().splitlines():
            tag,*a=line.split()
            result[tag]=list(map(int,a[:4]))+list(map(float,a[4:6]))+list(map(int,a[6:]))
        return dict(rows=result,seconds=time.perf_counter()-t)
    small=''
    exact={}
    for lang,(b,starts,meta) in books.items():
        lines=[]
        for tag,d,s,e,_ in cfg:
            off=rng.choice(starts[:64])
            letters=b[off:off+32]
            # Deliberately give every name the same reader and alternate
            # directions even within the same name.
            r=rng.randrange(1,83)
            wire=[]
            state=s
            cards=list(d)
            for i,c in enumerate(letters):
                wire.append(cards[r])
                cards[r],cards[0]=cards[0],cards[r]
                lo,hi=(r,83) if i%2 else (1,r+1)
                cards[lo:hi]=inputs.replay.shuffled(state,cards[lo:hi])
                state=state*pow(G,hi-lo-1+e,P)%P
            lines.append(task(lang+'.'+tag,d,s,e,wire))
        small+=packet(lang,32,starts[:64],lines)
        lines=[]
        for tag,d,s,e,_ in cfg:
            name='tiny.'+lang+'.'+tag
            wire=encode(b[:7],key_for(rng,len(meta['alphabet'])),d,s,e,True)[0]
            lines.append(task(name,d,s,e,wire))
            mass=0
            for acts in itertools.product((0,1),repeat=7):
                state=s
                deck=list(d)
                ranks=[]
                for c,z in zip(wire,acts):
                    r=deck.index(c)
                    if not r:break
                    ranks.append(r)
                    deck[0],deck[r]=deck[r],deck[0]
                    lo,hi=(r,83) if z else (1,r+1)
                    deck[lo:hi]=inputs.replay.shuffled(state,deck[lo:hi])
                    state=state*pow(G,hi-lo-1+e,P)%P
                if len(ranks)==7:
                    for off in starts[:64]:
                        pairs=set(zip(b[off:off+7],ranks))
                        mass+=len(pairs)==len(set(b[off:off+7]))
            exact[name]=mass
        small+=packet(lang,7,starts[:64],lines)
    ctrl=execute('repeat_controls',small)
    for k,row in ctrl['rows'].items():
        if k in exact:assert row[-1]==exact[k]
        else:assert row[0]==32
    assert len(ctrl['rows'])==48
    save('repeat_controls',ctrl)
    data=''
    for lang,(_,starts,_) in books.items():
        lines=[task(lang+'.'+tag+'.'+str(i),d,s,e,w[:32])
               for tag,d,s,e,ws in settings(eyes()[0]) for i,w in enumerate(ws)]
        data+=packet(lang,32,starts,lines)
    out=execute('repeat',data)
    print(len(out['rows']),out['seconds'])
    save('repeat',out)

if __name__=='__main__':run()
