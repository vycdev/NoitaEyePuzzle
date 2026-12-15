from common import *

def run():
    books=load_books()
    rng=stream('spacing')
    configs=list(settings())
    def row(tag,d,s,e,w,want=-1):
        return ' '.join(map(str,[tag,s,e,want,*d,*w]))
    def chunk(name,rev,n,items):
        return f'{name} {rev} {n} {len(items)}\n'+'\n'.join(items)+'\n'
    def execute(data,seconds):
        t=time.perf_counter()
        out=subprocess.run([exe],cwd=TMP,input=data,text=True,stdout=subprocess.PIPE,timeout=seconds,check=True)
        rows={}
        for line in out.stdout.splitlines():
            k,*r=line.split()
            rows[k]=[int(i) for i in r[:5]]+list(map(float,r[5:7]))+list(map(int,r[7:]))
        return dict(seconds=time.perf_counter()-t,rows=rows)
    exe=build('spacing')
    ctrl=''
    (TMP/'short').write_bytes(bytes([1,0,1,1,2,1,3,2,3,0,1,2]))
    for rev in range(2):
        tiny=[]
        for i in range(48):
            _,d,s,e,_=configs[i%12]
            tiny.append(row(f't{rev}.{i}',d,s,e,[rng.randrange(83) for _ in range(6)]))
        ctrl+=chunk('short',rev,6,tiny)
    for lang,(b,_,meta) in books.items():
        sep=len(meta['alphabet'])-1
        stripped=b.replace(bytes([sep]),b'')
        (TMP/(lang+'bare')).write_bytes(stripped)
        (TMP/(lang+'demo')).write_bytes(stripped[:500])
        for rev in range(2):
            trials=[]
            for j in range(24):
                _,d,s,e,_=configs[j%12]
                key=key_for(rng,sep+1)
                moves=list(d)
                state=s
                text=iter(stripped[:500][::-1 if rev else 1])
                wire=[]
                for t in range(32):
                    l=sep if t in (0,1,9,10,31) else next(text)
                    z=key.copy()
                    if j>=12 and t in (1,9,31):z[l]^=1
                    r,side=divmod(z[l],2)
                    wire.append(moves[r])
                    moves[0],moves[r]=moves[r],moves[0]
                    lo,hi=(r,83) if side else (1,r+1)
                    moves[lo:hi]=inputs.replay.shuffled(state,moves[lo:hi])
                    state=state*pow(G,hi-lo-1+e,P)%P
                trials.append(row(f'{lang}{rev}.{j}',d,s,e,wire,int(j<12)))
            ctrl+=chunk(lang+'demo',rev,32,trials)
    c=execute(ctrl,100)
    assert len(c['rows'])==192
    print('spacing controls',c['seconds'],flush=True)
    data=''
    panels,_=eyes()
    for lang in books:
        for rev in (0,1):
            trials=[row(f'{lang}.{rev}.{tag}.{k}',d,s,e,wire[:32])
                    for tag,d,s,e,wires in settings(panels) for k,wire in enumerate(wires)]
            data+=chunk(lang+'bare',rev,32,trials)
    out=execute(data,600)
    assert len(out['rows'])==96
    save('spacing',dict(controls=c,screen=out))
    for k in (0,1):
        a=[r for tag,r in out['rows'].items() if tag.endswith('.'+str(k))]
        print(k,[max(r[j] for r in a) for j in (0,1)],sum(r[2] for r in a))
if __name__=='__main__':run()
