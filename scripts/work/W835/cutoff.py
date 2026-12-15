from common import *

def run():
    books=load_books()
    cfg=list(settings())[::2]
    rng=stream('cutoff')
    exe=build('cutoff')
    def item(tag,s,dir,x,y,d,w):
        return ' '.join(map(str,[tag,s,dir,x,y,*d,*w]))
    def batch(f,n,starts,lines):
        return ' '.join(map(str,[f,n,len(starts),len(lines),*starts]))+'\n'+'\n'.join(lines)+'\n'
    def execute(control,data):
        t=time.perf_counter()
        name='cutoff_controls' if control else 'cutoff'
        with (TMP/(name+'.txt')).open('w') as f:
            subprocess.run([exe],cwd=TMP,input=str(int(control))+'\n'+data,stdout=f,
                           text=True,check=True,timeout=850)
        rows={}
        for line in (TMP/(name+'.txt')).read_text().splitlines():
            tag,*a=line.split()
            rows[tag]=list(map(int,a[:6]))+list(map(float,a[6:]))
        save(name,dict(rows=rows,seconds=time.perf_counter()-t))
        print(len(rows),time.perf_counter()-t,flush=True)
        return rows
    txt=bytes([0,1,0,2,1,2])
    (TMP/'shortcut').write_bytes(txt)
    tests=[]
    for i,(tag,d,s,e,_) in enumerate(cfg):
        wire=encode(txt,key_for(rng,3),d,s,i%2,True)[0]
        tests.append(item('tiny'+str(i),s,0,0,0,d,wire))
    ctrl=batch('shortcut',len(txt),[0],tests)
    for lang,(b,starts,meta) in books.items():
        lines=[]
        for i in range(24):
            tag,d,s,e,_=cfg[i%6]
            direction=i//6
            cut=[rng.randint(1,81) for _ in range(2)]
            off=rng.choice(starts[:64])
            key=key_for(rng,len(meta['alphabet']))
            state=s
            w=[]
            cards=list(d)
            for c in b[off:off+32]:
                r,h=divmod(key[c],2)
                w.append(cards[r])
                cards[r],cards[0]=cards[0],cards[r]
                lo,hi=(r,83) if h else (1,r+1)
                cards[lo:hi]=inputs.replay.shuffled(state,cards[lo:hi])
                extra=((direction>>h)&1)^(hi-lo<=cut[h])
                state=state*pow(G,hi-lo-1+extra,P)%P
            lines.append(item(lang+tag,s,direction,*cut,d,w))
        ctrl+=batch(lang,32,starts[:64],lines)
    assert len(execute(True,ctrl))==72
    data=''
    for lang,(b,starts,meta) in books.items():
        lines=[item(lang+'.'+tag[:-2]+'.'+str(i),s,-1,0,0,d,w[:32])
               for tag,d,s,e,ws in list(settings(eyes()[0]))[::2] for i,w in enumerate(ws)]
        data+=batch(lang,32,starts,lines)
    out=execute(False,data)
    reference=json.loads((OUT/'flags.json').read_text())['rows']
    for tag,a in out.items():
        cell,side,dir=tag.rsplit('.',2)
        if dir=='0':
            assert [reference[cell+'.'+cost+'.'+side][4] for cost in '01']==a[1:3]
if __name__=='__main__':run()
