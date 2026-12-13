"""Reconstruct packets from CSV and verify decision thresholds independently."""
import itertools,io,time,subprocess,json
from replay import read,out,generator,signs,ok,panels,flag


def shuffle(xs,arm,i,cut):
    r = generator(arm,i)
    ys = []
    for x in xs:
        part = x[cut:]
        while True:
            r.shuffle(part)
            if ok([x[cut-1]]+part):
                ys.append(x[:cut]+part)
                break
    return ys


def build(i,diagnostic=False):
    r = generator('text',i)
    d = {}
    for ss in signs.values():
        for s in ss:
            for w in s.split():
                if w not in d:
                    y = list(w)
                    if i:
                        r.shuffle(y)
                    d[w]=''.join(y)
    for names in ('ABC','ARBC'):
        for perm in (itertools.permutations(names) if diagnostic else [names]):
            order = ''.join(perm)
            for u,v,w in itertools.product(range(2),repeat=3):
                lookup = dict(A=u,B=v,C=w,R=0)
                phrases = [signs[k][lookup[k]].split() for k in order]
                pieces = [d[s] for z in phrases for s in z]
                m = sum(map(len,pieces[:-len(phrases[-1])]))
                options = ['' if j==0 or pieces[j-1][-1]!=q[0] else '|' for j,q in enumerate(pieces)]
                for breaks in itertools.product(*[('','|') if z else ('',) for z in options]):
                    src = ''.join(a+b for a,b in zip(breaks,pieces))
                    t = flag(src).replace('|','')
                    coords = [k for k,ch in enumerate(src) if ch!='|']
                    eligible = sum(c in set(t[:m]) for c in t[m:])>=4
                    if diagnostic or eligible:
                        yield order,f'{u}{v}{w}',t,coords,m,eligible


def emit(buf,i,xs,menu):
    print(i,len(menu),file=buf)
    for x in xs:
        print(len(x),*x,file=buf)
    for _,_,t,pos,m,_ in menu:
        print(t,m,*pos,file=buf)


def main():
    start = time.monotonic()
    xs = read()
    primary = list(build(0))
    diag = list(build(0,True))
    ref = json.loads((out/'compact.json').read_text())['scores']
    buf = io.StringIO()
    emit(buf,-1,xs,diag)
    emit(buf,0,xs,primary)
    for i in range(1,1000):
        emit(buf,i,shuffle(xs,'N',i,1),primary)
        test = list(build(i))
        assert len(test)==ref[str(1000+i)][0]
        emit(buf,1000+i,xs,test)
        emit(buf,2000+i,shuffle(xs,'N24',i,24),primary)
    print('packets ready',time.monotonic()-start,flush=True)
    raw = subprocess.check_output(['generated/work_W601/second'],input=buf.getvalue(),text=True)
    rows = {order:[0]*6 for order,*_ in diag}
    for order,_,_,_,_,elig in diag:
        rows[order][0]+=9
        rows[order][3]+=9*elig
    records = []
    n = 0
    for line in raw.splitlines():
        if line.startswith('p'):
            i,p,hit = map(int,line.split()[1:])
            order,bits,t,pos,m,elig = diag[i]
            rows[order][1]+=1
            rows[order][2]+=hit
            rows[order][4]+=elig
            rows[order][5]+=elig*hit
            records.append([order,bits,t,pos,m,elig,panels[p],hit])
        else:
            i,total,short,tight = map(int,line.split())
            if i>=0:
                _,count,span,gap = ref[str(i)]
                assert (total,short,tight)==(count,int(span<=130),int(gap<=15)),(i,total,short,tight,count,span,gap)
                n+=1
    assert n==2998
    for k,row in rows.items():
        print(k,row)
    (out/'second.json').write_text(json.dumps(dict(rows=rows,records=records,verified=n)))
    print('total',time.monotonic()-start)


if __name__=='__main__':
    main()
