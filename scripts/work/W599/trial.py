"""W599 literal test. Run with python3 -B from repository root."""
import csv, hashlib, json, random, re, sys, time, unicodedata
from collections import Counter
from pathlib import Path
sys.path.insert(0, 'scripts')
from work.W060.solver import ALPHABET as A, LENGTHS
from work.W596.screen import inputs, legal, names
import corpus

OUT = Path('results/work/W599')
BULK = Path('generated/work_W599')
WORDS = 'PRIDE TIME TRUTH DEATH'.split()
MENU = [o+s+f for o in 'LR' for s in '+-' for f in 'xy']
assert len(set(A)) == len(A) == 83


def setup(key):
    vals = []
    for word in WORDS:
        v = 0
        for c in word:
            v = (27*v + ord(c)-64)%83
        vals.append(v)
    return tuple(vals[::1 if key[0]=='L' else -1]), (1 if key[1]=='+' else -1)


def run(row,key,decode=True,fixed=False):
    (a,b,c,d),s = setup(key)
    out = []
    for r in row:
        v = (r + (-s if decode else s)*(a+b*c))%83
        out.append(v)
        feed = v if (key[2]=='x')==decode else r
        if not fixed:
            a,b,c,d = b,c,d,(a+feed+d*d)%83
    return tuple(out),(a,b,c,d)


def check(x,y,end,key):
    # Independent forward replay as a single lag sequence.
    words = WORDS if key.startswith('L') else WORDS[::-1]
    h = [sum(' ABCDEFGHIJKLMNOPQRSTUVWXYZ'.index(c)*27**j
             for j,c in enumerate(w[::-1]))%83 for w in words]
    s = (-1)**(key[1]=='-')
    wire = []
    for i,r in enumerate(x):
        wire.append((r+s*(h[i]+h[i+1]*h[i+2]))%83)
        u = wire[-1] if key.endswith('y') else r
        h.append((h[i]+u+pow(h[i+3],2,83))%83)
    assert tuple(wire)==y and tuple(h[-4:])==end
    b,c,d,e = end
    for i in reversed(range(len(y))):
        a = (e-d*d-(x if key.endswith('x') else y)[i])%83
        assert (y[i]-x[i]-s*(a+b*c))%83==0
        if key.endswith('y'):
            assert a==(e-y[i]-d*d)%83
        elif s==-1:
            assert a==(e-y[i]-b*c-d*d)*42%83
        else:
            assert (e-y[i]+b*c-d*d)%83==0
        b,c,d,e = a,b,c,d
        assert [b,c,d,e]==h[i:i+4]
    assert (b,c,d,e)==setup(key)[0]


def books(lang):
    path = 'english_pg5186' if lang=='EN' else 'finnish_pg7000'
    s = Path('data/reference_texts/kalevala_'+path+'.txt').read_text(encoding='utf-8-sig')
    s = s.split('*** END OF THE PROJECT GUTENBERG')[0]
    if lang=='EN':
        chunks = re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',s.split('\nEPILOGUE\n')[0])[1:]
        chunks = [c.lstrip().split('\n',1)[1] for c in chunks]
    else:
        chunks = re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',s)[1:]
    assert len(chunks)==50
    return [' '.join(re.findall('[A-ZÅÄÖ]+',unicodedata.normalize('NFC',c).upper())) for c in chunks]


def control(rows,key):
    counts = Counter()
    by_lag = Counter()
    for x in rows:
        y,t = run(x,key,False)
        assert run(y,key)==(x,t)
        check(x,y,t,key)
        z,_ = run(x,key,False,True)
        assert run(z,key,True,True)[0]==x
        mismatch = sum(a!=b for a,b in zip(y,z))
        assert mismatch==sum(a!=b for a,b in zip(x,run(y,key,True,True)[0]))
        counts['constant_differences']+=mismatch
        counts['panels_different']+=bool(mismatch)
        for i,v in enumerate(y):
            corrupt = y[:i]+((v+1)%83,)+y[i+1:]
            u,_ = run(corrupt,key)
            assert u[:i]==x[:i] and u[i]==(x[i]+1)%83
            z1 = z[:i]+((z[i]+1)%83,)+z[i+1:]
            assert run(z1,key,True,True)[0]==x[:i]+((x[i]+1)%83,)+x[i+1:]
            counts['edits']+=1
            counts['later']+=len(x)-1-i
            for j in range(i+1,len(x)):
                if u[j]!=x[j]:
                    by_lag[j-i]+=1
                    counts['changed']+=1
    return dict(counts=counts,changes_by_lag=[by_lag[i] for i in range(1,max(map(len,rows)))])


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W599|{arm}|{i}'.encode()).digest(),'big'))


def null(packet,i):
    r = rng('N',i)
    out = []
    for row in packet:
        while True:
            x = list(row[1:])
            r.shuffle(x)
            b = (66,*x)
            if legal(b):
                assert sorted(b)==sorted(row)
                out.append(b)
                break
    return out


def render(x):
    return ''.join(A[v] for v in x)


def score(row):
    return max(map(len,re.findall('[A-Za-zÅÄÖ ]+',row)),default=0)


def test(packet):
    texts,stats,ends = {},{},{}
    for key in MENU:
        rows,final = [],[]
        for b in packet:
            x,t = run(b[1:],key)
            check(x,b[1:],t,key)
            rows.append(render(x))
            final.append(t)
        texts[key] = rows
        stats[key] = list(map(score,rows))
        ends[key] = final
    return texts,stats,ends


def best(stats):
    k = max(MENU,key=lambda k:max(stats[k]))
    return max(stats[k]),k


def main():
    start = time.perf_counter()
    dev = {}
    for key in MENU:
        x = tuple(range(83))
        y,t = run(x,key,False)
        assert run(y,key)==(x,t)
        check(x,y,t,key)
    for lang in ['EN','FI']:
        rows = [tuple(map(A.index,s[:n-1])) for s,n in zip(books(lang),LENGTHS)]
        assert sum(map(len,rows))==1018
        dev[lang] = {key:control(rows,key) for key in MENU}
    packet = inputs()
    raw = corpus.load()
    frame = [raw[n]['values'][:2] for n in corpus.NAMES]
    texts,stats,ends = test(packet)
    actual = best(stats)[0]
    draws = []
    top = -1
    for i in range(199):
        txt,st,_ = test(null(packet,i))
        m,k = best(st)
        draws.append([max(st[key]) for key in MENU])
        if m>top:
            top = m
            winner = dict(rep=i,key=k,score=m,rows=txt[k])
    bulk = BULK/'read.json'
    bulk.write_text(json.dumps(dict(actual=texts,null=winner),ensure_ascii=False,indent=1)+'\n')
    results = dict(seed=setup('L+x')[0],alphabet=A,frame=frame,menu=MENU,dev=dev,
                   scores=stats,ends=ends,null_scores=draws,top=[top,winner['rep'],winner['key']],
                   ge=sum(max(x)>=actual for x in draws),seconds=time.perf_counter()-start,
                   read_sha256=hashlib.sha256(bulk.read_bytes()).hexdigest(),bytes=bulk.stat().st_size)
    (OUT/'trial.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
    print({k:v for k,v in results.items() if k not in ('dev','ends','null_scores')})
    print(Counter(map(max,draws)))
    for k in MENU:
        print(k,*[list(dev[l][k]['counts'].values()) for l in dev])


if __name__=='__main__':
    main()
