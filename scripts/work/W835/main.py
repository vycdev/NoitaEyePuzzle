"""Run controls, then supplied-text checks. No passage or table is saved."""
from collections import Counter
import statistics
from common import *

def task(tag,d,s,extra,wires,keys=()):
    return ' '.join(map(str,[tag,s,extra,*d,*wires[0],*wires[1],*(x for k in keys for x in k)]))

def batch(name,starts,tasks):
    return ' '.join(map(str,[name,len(starts),*starts,len(tasks)]))+'\n'+'\n'.join(tasks)+'\n'

def solve(data,limit):
    t=time.perf_counter()
    res=subprocess.run([TMP/'test'],cwd=TMP,input=data,capture_output=True,text=True,timeout=limit)
    if res.returncode:
        print(res.stdout[-2000:],res.stderr)
        res.check_returncode()
    rows={}
    for line in res.stdout.splitlines():
        kind,*fields=line.split()
        if kind=='T':
            tag,=fields
            assert tag not in rows
            rows[tag]=row=dict(levels=[])
            local=[]
        elif kind=='L':
            last,paths,starts,digest,*x=map(int,fields)
            assert len(x)==7+2*(last+1)
            local.append(dict(last=last,paths=paths,starts=starts,digest=str(digest),
                              failures=x[:3],first=x[3:7],counts=x[7:8+last],mass=x[8+last:]))
        elif kind=='J':
            pairs,success,reader,bit=map(int,fields)
            assert len(local)==2 and local[0]['paths']*local[1]['paths']==success+reader+bit
            row['levels'].append(dict(local=local,pairs=pairs,accepted=success,reader=reader,bit=bit))
            local=[]
        else:
            assert kind=='R'
            row.update(visits=int(fields[0]),joins=int(fields[1]),cap=int(fields[2]),cpu=list(map(float,fields[3:])))
            assert not row['cap']
    return dict(seconds=time.perf_counter()-t,rows=rows)

def plants(books):
    rng=stream('plants')
    pieces=[]
    extra_info=[]
    configs=list(settings())
    for lang,(book,starts,meta) in books.items():
        for j in range(24):
            tag,d,s,extra,_=configs[j%12]
            # Require terminal introductions in alternating sides. Both
            # positive and deliberately conflicting cases share letter one.
            left,right=((23,19),(39,63),(63,39),(63,63))[j%4]
            def sample(t,c=None):
                while True:
                    i=rng.choice(starts)
                    if c is not None and book[i]!=c:continue
                    x=book[i:i+64]
                    if x[t] not in x[:t]:return i,x
            i,x=sample(left)
            h,y=sample(right,x[0])
            while x[:10]==y[:10]:h,y=sample(right,x[0])
            key=key_for(rng,len(meta['alphabet']))
            for l,code in zip(dict.fromkeys(x),[2,165]):
                if code//2 in [v//2 for v in key]:
                    q=next(m for m,v in enumerate(key) if v//2==code//2)
                    key[l],key[q]=key[q],key[l]
                key[l]=code
            assert len(set(q//2 for q in key))==len(key)
            bad=key.copy()
            bad[x[0]]^=1
            X,xc=encode(x,key,d,s,extra,True)
            Y,yc=encode(y,key,d,s,extra,True)
            Z,_=encode(y,bad,d,s,extra,True)
            assert xc!=yc and Y[:20]!=Z[:20]
            def bindings(codes):
                return {l:divmod(v,2) for l,v in enumerate(codes)}
            assert search.combine(bindings(key),bindings(bad))[1]=='binding'
            # W714 name/gap check on the supplied traces (independent of end).
            for a in (x,y):
                assert search.pattern(bytes(key[l]//2 for l in a))==search.pattern(a)
            def pad(k):return k+[0]*(30-len(k))
            f='plant'+lang+str(j)
            (TMP/f).write_bytes((x+y)*2)
            pieces.append(batch(f,[0,64,128,192],[
                task('p+'+lang+str(j),d,s,extra,[X,Y],[pad(key)]*2),
                task('p-'+lang+str(j),d,s,extra,[X,Z],[pad(key),pad(bad)])]))
            extra_info.append([lang,j,tag,i,h,left,right,xc[-1],yc[-1]])
    res=solve(''.join(pieces),120)
    out={}
    for k,row in res['rows'].items():
        levels=row['levels']
        pos=k.startswith('p+')
        assert len(levels)==(3 if pos else 1)
        assert all(t['pairs']>=4 if pos else t['pairs']==0 and t['bit']>0 for t in levels)
        out[k]=dict(visits=row['visits'],joins=row['joins'],
                    levels=[[z['pairs'],z['accepted'],z['reader'],z['bit']] for z in levels])
    return dict(spec=extra_info,checks=out,seconds=res['seconds'])

def x4(books):
    configs=list(settings())
    rng=stream('X4')
    scores={}
    for lang,(book,_,meta) in books.items():
        def sample(n):
            i=rng.randrange(len(book)+1-n)
            return book[i:i+n]
        for k in range(1,5):
            h=[Counter(),Counter()]
            bycell={tag:Counter() for tag,*_ in configs}
            for j in range(2000):
                tag,d,s,extra,_=configs[j%12]
                text=sample(80)
                while True:
                    edit=sample(k)
                    if edit[0]!=text[20] and edit[-1]!=text[19+k]:break
                key=key_for(rng,len(meta['alphabet']))
                x,c=encode(text,key,d,s,extra,j<12)
                y,f=encode(text[:20]+edit+text[20+k:],key,d,s,extra,j<12)
                assert x[:20]==y[:20] and x[20]!=y[20]
                z=next((t for t in range(1,41) if x[t+20:t+24]==y[t+20:t+24]),41)
                same=c[20+k]==f[20+k]
                assert same==(c[-1]==f[-1])
                h[int(same)][z]+=1
                bycell[tag][z]+=1
            def summary(a):
                n=sum(a.values())
                return dict(n=n,median=statistics.median(a.elements()) if n else None,
                            fast=sum(a[t] for t in range(1,5)),hist=a)
            scores[lang+str(k)]=dict(all=summary(h[0]+h[1]),same=summary(h[1]),different=summary(h[0]),
                                      settings={tag:summary(a) for tag,a in bycell.items()})
            print(lang,k,scores[lang+str(k)]['all'],flush=True)
    return scores

def controls():
    t=time.perf_counter()
    exe=build('test')
    small=list(map(int,subprocess.check_output([exe,'tiny']).split()))
    books=load_books()
    result=plants(books)
    print('tiny',small,'plants',len(result['checks']),flush=True)
    scores=x4(books)
    save('controls',dict(tiny=small,plants=result,X4=scores,seconds=time.perf_counter()-t))

def primary():
    assert len(json.loads((OUT/'controls.json').read_text())['plants']['checks'])==96
    books=load_books()
    panels,info=eyes()
    info['books']={lang:m for lang,(_,_,m) in books.items()}
    info['deals']={tag:sha(b) for tag,b in deals().items()}
    save('inputs',info)
    for restricted in (False,True):
        data=[]
        for lang,(_,starts,_) in books.items():
            tasks=[]
            for rep,lab,head in packets():
                if not restricted and rep!='eye':break
                vals=set()
                for tag,d,s,extra,wires in settings(panels,lab,head):
                    tasks.append(task('.'.join([rep,lang,tag]),d,s,extra,wires))
                    vals.add((d,s,extra,wires))
                assert len(vals)==12
            data.append(batch(lang,starts[:1000] if restricted else starts,tasks))
        result=solve(''.join(data),600 if restricted else 1800)
        name='restricted' if restricted else 'full'
        assert len(result['rows'])==(408 if restricted else 24)
        save(name,result)
        print(name,result['seconds'],len(result['rows']))
        for k,row in result['rows'].items():
            if k.startswith('eye'):
                print(k,[(z['last'],z['starts'],z['paths']) for z in row['levels'][0]['local']],
                      [z['pairs'] for z in row['levels']],row['visits'])
if __name__=='__main__':
    if sys.argv[1]=='controls':controls()
    elif sys.argv[1]=='primary':primary()
    else:raise ValueError(sys.argv)
