"""Follow-up 10. Locate rare cycle hits, check them by full-state loops."""
from inputs import *
from orbit import prepare

def control():
    rng=random.Random(754)
    w=bytes([0,1]*40)
    s=pow(16807,-1,P)*(P//2+1)%P
    z=model(w,[81,17],[2,2,81],1)
    y=[(v+int((81*(s*pow(16807,t+1,P)%P)+P//2)//P))%82 for t,v in enumerate(z)]
    jobs=[j for i in rng.sample(range(1,21),9) for j in (i,i+40)]
    buf=line(w)+line(y)+line([2,1,s])+line(jobs)
    log,rc=run_native([G/'direct','C'],buf)
    print(log)
    assert rc==0
    return dict(log=log,sha256=sha(buf.encode()))

def run(mode):
    if mode=='C':
        save('direct_control',control())
        return
    assert (OUT/'direct_control.json').is_file()
    receipt=json.loads((OUT/('wide'+mode+'.json')).read_bytes())
    assert receipt['rc']==0
    src={}
    for lang in ('FI','EN'):
        a,text,_=books()[lang]
        src[lang]=(a,text)
        src[lang+'ns']=(a-1,text.replace(bytes([a-1]),b''))
    blocks={k:[] for k in src}
    last={k:[0]*8 for k in src}
    cursor={k:0 for k in src}
    for ln in (G/('wide'+mode+'.log')).read_text().splitlines():
        lang,n,size,cpu,*vals=ln.split()
        for i in range(8):
            exact=int(vals[i*7+5])
            delta=exact-last[lang][i]
            assert delta>=0
            if delta:blocks[lang].append([cursor[lang],int(n),i,delta])
            last[lang][i]=exact
        cursor[lang]=int(n)
    data=''.join(map(line,prepare().values()))
    for lang,(a,text) in src.items():
        assert cursor[lang]==len(text)-79 and last[lang]==[r[5] for r in receipt['results'][lang]['stats']]
        data+=line([lang,a,len(text)])+line(text)+line([len(blocks[lang])])+''.join(map(line,blocks[lang]))
    print(blocks)
    other=0 if mode=='A' else len(json.loads((OUT/'directA.json').read_bytes())['records'])-1
    assert other+sum(sum(v) for v in last.values())<=16
    t=time.perf_counter()
    log,rc=run_native([G/'direct',mode],data)
    wall=time.perf_counter()-t
    print(log)
    assert not rc and 'omitted' not in log
    rows=[ln.split() for ln in log.splitlines()]
    assert all(int(r[-2])==0 for r in rows)
    save('direct'+mode,dict(blocks=blocks,records=rows,input_sha256=sha(data.encode()),wall=wall))
if __name__=='__main__':run(sys.argv[1])
