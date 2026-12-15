from common import *

def run():
    books=load_books()
    cfg=list(settings())
    rng=stream('radius')
    exe=build('radius')
    def task(tag,d,s,e,off,w,marks=()):
        return ' '.join(map(str,[tag,s,e,off,*d,*w,*marks]))+'\n'
    def execute(control):
        data=str(int(control))+'\n'
        if not control:
            cfg=list(settings(eyes()[0]))
        else:
            cfg=list(settings())
        for lang,(b,starts,meta) in books.items():
            name=lang
            alphabet=len(meta['alphabet'])
            rows=[]
            if control:
                name+='edits'
                (TMP/name).write_bytes(b[:starts[127]+64])
            for tag,d,s,e,wires in cfg:
                if control:
                    for j in range(4):
                        key=key_for(rng,alphabet)
                        off=rng.choice(starts[:128])
                        x=bytearray(b[off:off+64])
                        places=([0,31,63],[61,62,63],[],rng.sample(range(64),3))[j]
                        for i in places:x[i]=(x[i]+rng.randrange(1,alphabet))%alphabet
                        w,c=encode(x,key,d,s,e,True)
                        marks=[0]*83
                        for q in key:marks[q//2]=q%2
                        rows.append(task(lang+'.'+tag+'.'+str(j),d,s,e,off,w,marks))
                else:
                    for j,w in enumerate(wires):rows.append(task(lang+'.'+tag+'.'+str(j),d,s,e,-1,w))
            data+=f'{name} {alphabet-1} {len(rows)}\n'+''.join(rows)
        stem='radius'+('_practice' if control else '')
        t=time.perf_counter()
        with (TMP/stem).with_suffix('.txt').open('w') as f:
            subprocess.run([exe],cwd=TMP,input=data,text=True,stdout=f,timeout=1190,check=True)
        records={}
        for line in (TMP/stem).with_suffix('.txt').read_text().splitlines():
            tag,*ns=line.split()
            if tag=='small':
                records[tag]=list(map(int,ns))
                continue
            records[tag]=dict(zip('visits stops candidates extended width_fail survivors hash'.split(),map(int,ns[:7])))
            records[tag]['cpu']=list(map(float,ns[7:9]))
            records[tag]['stop_hist']={i:int(k) for i,k in enumerate(ns[9:]) if int(k)}
        out=dict(seconds=time.perf_counter()-t,rows=records)
        print(stem,len(records),out['seconds'],flush=True)
        save(stem,out)
        return out
    assert len(execute(True)['rows'])==97
    execute(False)

if __name__=='__main__':run()
