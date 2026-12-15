from common import *

def run():
    books=load_books()
    rng=stream('relaxed')
    exe=build('relaxed')
    cfg=list(settings())
    def row(tag,d,s,e,ws):
        return ' '.join(map(str,[tag,s,e,*d,*ws[0][:24],*ws[1][:20]]))+'\n'
    def execute(data):
        t=time.perf_counter()
        r=subprocess.check_output([exe],cwd=TMP,input=data,text=True)
        return {k:list(map(int,v)) for k,*v in (line.split() for line in r.splitlines())},time.perf_counter()-t
    ctrl=''
    for lang,(b,starts,meta) in books.items():
        w=len(meta['alphabet'])
        ctrl+=f'{lang} {w-1} 1 24\n'
        for tag,d,s,e,_ in cfg:
            key=key_for(rng,w)
            key[b[1]]=key[b[0]]^1
            alt=key.copy()
            alt[b[0]]=key[b[2]]
            x=encode(b[:24],key,d,s,e,True)[0]
            for i,k in enumerate([key,alt]):
                y=encode(b[:20],k,d,s,e,True)[0]
                ctrl+=row(lang+'.'+tag+'.'+str(i),d,s,e,[x,y])
    tests,secs=execute(ctrl)
    for k,r in tests.items():
        assert r[0] and r[7] and r[-1]==int(k[-1]=='0') and r[-2]==r[-1]
    tag,d,s,e,ws=next(v for v in settings(eyes()[0]) if v[0]=='D.1.1')
    result,t=execute('EN 26 0 1\n'+row(tag,d,s,e,ws))
    a=json.loads((OUT/'repeat.json').read_text())['rows']
    assert [a['EN.'+tag+'.'+str(i)][6+n] for i,n in enumerate([24,20])]==result[tag][0:14:7]
    print(result)
    save('relaxed',dict(controls=tests,seconds=[secs,t],rows=result))
if __name__=='__main__':run()
