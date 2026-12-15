"""Third search for counts, delay aliases, independent replay and enlarged menu."""
from main import *
from contextlib import contextmanager
import itertools

J=ct.CDLL(str(TMP/'index.dylib'))
ptr,num,string = ct.c_void_p,ct.c_int,ct.c_char_p
J.make_table.argtypes=[num]*4
J.make_table.restype=ptr
J.drop_table.argtypes=[ptr]
J.drop_table.restype=None
J.permutation.argtypes=[ptr,num,num,ptr]
J.permutation.restype=None
J.scores.argtypes=[string]*3+[ptr,num,num,ptr]
J.scores.restype=None
J.get_slots.argtypes=[string]*3+[ptr,num,num,ptr]
WIDE=4097
def read(name):return json.loads((OUT/(name+'.json')).read_text())

@contextmanager
def board(state=BASE,first=82,width=WIDE):
    b=J.make_table(state,first,width,N)
    try:yield b
    finally:J.drop_table(b)

def scores(b,rows,d=D,first=82,width=WIDE):
    out=(num*(2*width))()
    J.scores(d,SIZES,b''.join(rows),b,first,width,out)
    return list(out)

def slots(b,rows,setting,d=D):
    buf=ct.create_string_buffer(TOTAL)
    if not J.get_slots(d,SIZES,b''.join(rows),b,*setting,buf): return None
    return cut(bytes(d[v] for v in buf.raw))

def checkmask(b,state,k):
    dest=ct.create_string_buffer(82)
    raw,q=masks(state,k)
    for i,x in enumerate(q):
        J.permutation(b,k,i,dest)
        assert dest.raw==x

def overlap2(hits,plants):
    cells=[set(zip(range(a,a+n), range(b,b+n))) for p,a,q,b,n,r in hits]
    return [max([0]+[len(c.intersection(zip(range(a,a+n), range(b,b+n))))
                for (u,_,v,*rest),c in zip(hits,cells) if p==u and q==v]) for p,a,q,b,n,j in plants]

def matched(b,lang,law,i,width,old=None):
    batch='W819-delay' if old is None else 'W819-main'
    rec=sample(lang,law,i,batch)
    if old is None:source_check(lang,law,i,rec,batch)
    _,_,plants,rr,z,base=rec
    if old is None:
        r=rng('delay',lang,law,i)
        s=r.randrange(2*width)
        unrelated=r.randrange(1,M)
    else:
        s=i%4
        unrelated=rng('unrelated',lang,law,i).randrange(1,M)
    setting=(82+s//2,s%2)
    if old is None:checkmask(b,BASE,setting[0])
    allscores=[]
    for src,state in ((z,BASE),(z,unrelated),(base,BASE)):
        # Print with the alternate slot code (reverse direction) and check W819's first route.
        flip=(setting[0],1-setting[1])
        if state==BASE:
            g=slots(b,src,flip)
        else:
            with board(state,setting[0],1) as other:
                g=slots(other,src,flip)
        assert g==convert(src,D,state,setting)
        vals=scores(b,g,width=width)
        allscores.append(vals)
        if len(allscores)==1:
            assert slots(b,g,setting)==z
            h,hits=find(z)
            assert h==vals[s]
            o=overlap2(hits,plants)
            raw,rawhits=find(g)
            ro=overlap2(rawhits,plants)
        if old is None:
            ix=vals.index(max(vals))
            win=(82+ix//2,ix%2)
            cells=convert(g,D,BASE,win,True)
            assert cells==slots(b,g,win)
            assert find(cells)[0]==vals[ix]
    if old is not None:assert [s,rr,o,*allscores]==old
    return [s,rr,o,allscores[0][s],*[max(x) for x in allscores],
            max(allscores[0][:s]+allscores[0][s+1:]),raw,ro]

def stats(rows):
    s,rr,o,truth,a,b,c,other,raw,ro=zip(*rows)
    det=Counter(sum(v>=20 for v in z) for z in o)
    return dict(n=len(s),redraw=sum(rr),detected=det,pass_power=det[3]+det[4],
        unrelated_ge3=sum(x>=3 for x in b),none_ge3=sum(x>=3 for x in c),
        maxima=[Counter(x) for x in (a,b,c)],truth=Counter(truth),
        other_better=sum(x>y for x,y in zip(other,truth)),other_equal=sum(x==y for x,y in zip(other,truth)),
        printed=Counter(raw),visible=Counter(sum(v>=20 for v in z) for z in ro))

def replay():
    start=time.perf_counter()
    meta=read('main')
    eye=[bytes(x[1:]) for x in I.E]
    report={}
    with board(width=2) as b:
        for lang,law in C.CELLS:
            name=lang+'-'+law
            old=read(name)
            group=stats([matched(b,lang,law,i,2,row) for i,row in enumerate(old)])
            report[name]=group
            assert group['pass_power']==meta['groups'][name]['power']
            print(name,group,flush=True)
        for k in (82,83):checkmask(b,BASE,k)
        obs=scores(b,eye,width=2)
        assert obs==[x[0] for x in meta['eye']['settings']]
        report['eye']=obs
        for tag in ('head','stream'):
            old=read(tag)
            assert len(old)==1999
            tail=1
            for i,expected in enumerate(old):
                d,state=comparison(tag,i)
                if state==BASE:
                    result=scores(b,eye,d,width=2)
                else:
                    with board(state,width=2) as alt:
                        result=scores(alt,eye,width=2)
                assert expected==result
                tail+=max(obs)<=max(result)
            assert tail==meta['eye']['null'][tag]['tail']
            report[tag]=tail
    report['seconds']=time.perf_counter()-start
    print(report['seconds'])
    save('replay.json',report)

def delays(part):
    start=time.perf_counter()
    eye=[bytes(x[1:]) for x in I.E]
    summary={}
    with board() as b:
        if part=='plants':
            for lang,law in C.CELLS:
                name=lang+'-'+law
                data=[matched(b,lang,law,i,WIDE) for i in range(100)]
                summary[name]=stats(data)
                save('delay-'+name+'.json',data)
                print(name,summary[name],time.perf_counter()-start,flush=True)
        elif part=='eye':
            allscores=scores(b,eye)
            found=[]
            for j in range(WIDE):
                k=82+j
                checkmask(b,BASE,k)
                for inv in (0,1):
                    setting=(k,inv)
                    z=slots(b,eye,setting)
                    assert z==convert(eye,D,BASE,setting,True)
                    score,hits=find(z)
                    assert score==allscores[2*j+inv]
                    if score:found.append([k,inv,score,hits])
            summary.update(hist=Counter(allscores),maximum=max(allscores),hits=found)
            print(summary['hist'])
        else:
            assert part in ('head','stream')
            wins=[]
            hist=Counter()
            for i in range(999):
                r=rng('delay',part,i)
                if part=='head':
                    d=bytes(r.sample(D[:74],74))+D[74:]
                    state=BASE
                    h=scores(b,eye,d)
                else:
                    d=D
                    state=r.randrange(1,M)
                    with board(state) as alt:
                        h=scores(alt,eye)
                hist.update(h)
                m=max(h)
                w=h.index(m)
                wins.append([m,w,h.count(m)])
                if m>=0:
                    u=convert(eye,d,state,(82+w//2,w%2),True)
                    assert find(u)[0]==m
                else:
                    assert d[0]==eye[0][0]
                if (i+1)%200==0:print(part,i+1,time.perf_counter()-start,flush=True)
            dist=Counter(w[0] for w in wins)
            obs=read('delay-eye')['maximum']
            tail=1+sum(v for k,v in dist.items() if k>=obs)
            summary.update(hist=hist,maxima=dist,tail=tail,p=tail/1000,wins=wins)
            print(part,dist,tail)
    summary['seconds']=time.perf_counter()-start
    print(part,summary['seconds'],flush=True)
    save('delay-'+part+'.json',summary)

if __name__=='__main__':
    for job in sys.argv[1:]:
        if job=='replay':replay()
        else:delays(job)
