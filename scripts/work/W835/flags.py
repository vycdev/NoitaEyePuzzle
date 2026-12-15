from main import *

def run():
    books=load_books()
    rng=stream('flags')
    exe=build('flags')
    def item(tag,s,e,k,d,w):
        return ' '.join(map(str,[tag,s,e,k,*d,*w[:32]]))
    def execute(control):
        data=str(int(control))+'\n'
        cfg=list(settings(None if control else eyes()[0]))
        for lang,(b,starts,meta) in books.items():
            trials=[]
            for tag,d,s,e,wire in cfg:
                if not control:
                    for side,w in enumerate(wire):
                        trials.append(item(lang+'.'+tag+'.'+str(side),s,e,-1,d,w))
                    continue
                while True:
                    i=rng.choice(starts[:256])
                    text=b[i:i+32]
                    if text[-1] not in text[:-1]:break
                key=key_for(rng,len(meta['alphabet']))
                for k in (0,1,2):
                    flags=set([text[-1],text[0]][:k])
                    cards=list(d)
                    state=s
                    w=[]
                    for c in text:
                        r,end=divmod(key[c],2)
                        w.append(cards[r])
                        cards[r],cards[0]=cards[0],cards[r]
                        lo,hi=(r,83) if end else (1,r+1)
                        cards[lo:hi]=inputs.replay.shuffled(state,cards[lo:hi])
                        state=state*pow(G,hi-lo-1+(e^(c in flags)),P)%P
                    trials.append(item(lang+'.'+tag+'.'+str(k),s,e,k,d,w))
            data+=batch(lang,starts[:256] if control else starts,trials)
        name='flags_controls' if control else 'flags'
        t=time.perf_counter()
        with (TMP/(name+'.txt')).open('w') as f:
            subprocess.run([exe],cwd=TMP,input=data,text=True,stdout=f,timeout=710,check=True)
        rows={}
        for line in (TMP/(name+'.txt')).read_text().splitlines():
            tag,*a=line.split()
            rows[tag]=list(map(int,a[:2]))+list(map(float,a[2:4]))+list(map(int,a[4:]))
        assert len(rows)==(73 if control else 48)
        if not control:
            ref=json.loads((OUT/'frontier.json').read_text())['rows']
            local=json.loads((OUT/'full.json').read_text())['rows']
            for tag,r in rows.items():
                cell,k=tag.rsplit('.',1)
                assert r[4]==(ref[cell][2] if int(k) else local['eye.'+cell]['levels'][0]['local'][0]['last'])
            assert all(sum(r[i] for r in rows.values())<360 for i in [2,3])
        save(name,dict(seconds=time.perf_counter()-t,rows=rows))
        print(name,len(rows),time.perf_counter()-t,flush=True)
    execute(True)
    execute(False)
if __name__=='__main__':run()
