from verify import build
from inputs import OUT,TMP,SEED,cells,books,save
from checks import encode,planted_key
from search import Position,Budget,combine
from edits import distance
import itertools,random,time,subprocess,json
from collections import Counter


def scripts(n):
    def direct(i,left,word):
        if len(word)==n:
            yield word
            return
        yield from direct(i+1,left,word+(i,))
        if left:
            yield from direct(i+1,left-1,word+(-1,))
            yield from direct(i,left-1,word+(-1,))
            yield from direct(i+1,left-1,word)
    exact = set(direct(0,2,()))
    projected = set()
    for h in range(3):
        k = n-h
        for holes in itertools.combinations(range(n),h):
            gaps = Counter(p-j for j,p in enumerate(holes))
            for d,e in itertools.combinations_with_replacement(range(k+1),2):
                cuts = Counter(t for t in (d,e) if t<k)
                if sum((cuts | gaps).values())>2:
                    continue
                it = iter(j+(j>=d)+(j>=e) for j in range(k))
                projected.add(tuple(-1 if t in holes else next(it) for t in range(n)))
    assert exact==projected
    return len(exact)


def oracle(cell,source,wire,sep,avail):
    def feasible(w):
        n = len(w)
        m = Position(cell,Budget())
        plain = [source[i:i+l] for i in range(len(source)-avail+1) if not i or source[i-1]==sep
                 for l in range(n-2,n+3)]
        return [k for cand in itertools.product(range(sep+1),repeat=n)
                if any(distance(cand,j)<=2 for j in plain)
                for k,d in m.extend(w,cand,0,0,n,m.start,{})]
    x,y = map(feasible,wire)
    return int(any(combine(a,b)[1]=='ok' for a in x for b in y))


def controls(exe):
    rng = random.Random(SEED)
    todo,expect = [],[]
    def add(l,c,sep,txt,avail,x,y):
        todo.append(' '.join([str(l),str(c),str(len(x)),str(len(y)),str(sep),str(avail),
                   ''.join(chr(65+k) for k in txt),
                   *[''.join(chr(33+k) for k in w) for w in (x,y)]]))
    for c,cell in enumerate(cells()):
        for trial in range(4):
            txt = bytes(rng.choices(range(2),k=3)+[2]+rng.choices(range(2),k=7))
            key = planted_key(rng,3)
            x = encode(cell,bytes(rng.choices(range(3),k=5)),key)
            y = encode(cell,bytes(rng.choices(range(3),k=5)),key if trial%2 else planted_key(rng,3))
            add(2,c,2,txt,7,x,y)
            expect.append(oracle(cell,txt,[x,y],2,7))
    for l,(_,book,starts,_) in enumerate(books()):
        for c,cell in enumerate(cells()):
            sep = max(book)
            key = planted_key(rng,sep+1)
            texts = []
            for p,n in enumerate((24,20)):
                i = starts[p+3]
                op = ('SS','DD','II','IS','DS','DI')[(c+p)%6]
                k = n+op.count('D')-op.count('I')
                src = book[i:i+k]
                word = list(src)
                for j,o in enumerate(op):
                    loc = j if c<6 else len(word)-1 if j else 0
                    if o=='S':
                        word[loc]=(word[loc]+1)%(sep+1)
                    if o=='D':
                        word.pop(loc)
                    if o=='I':
                        word.insert(loc,sep)
                assert len(word)==n and distance(word,src)<=2
                texts.append(encode(cell,word,key))
            add(l,c,sep,book[:starts[6]+64],64,*texts)
            expect.append(1)
    prior = None
    for audit in ('0','1'):
        rows = subprocess.check_output([exe,audit,'1'],cwd=TMP,input='\n'.join(todo)+'\n',text=True)
        got = [int(line.split()[5]) for line in rows.splitlines()]
        assert got==expect,[(i,u,v) for i,(u,v) in enumerate(zip(got,expect)) if u!=v]
        if prior:
            assert rows==prior,[(a,b) for a,b in zip(prior.splitlines(),rows.splitlines()) if a!=b][:6]
        prior = rows
    return dict(tiny=len(expect)-24,yes=sum(expect)-24,no=expect.count(0),bilingual=24,
                distinct_scripts={n:scripts(n) for n in (5,20,24)})


if __name__=='__main__':
    exe = build('two')
    start = time.perf_counter()
    tests = controls(exe)
    print(tests,flush=True)
    prior = json.loads((OUT/'edits.json').read_text())['cells']
    data = {}
    timings = []
    for audit in ('0','1'):
        t = time.perf_counter()
        out = subprocess.run([exe,audit,'0'],cwd=TMP,stdout=subprocess.PIPE,text=True,
                             timeout=1200,check=True)
        timings.append(time.perf_counter()-t)
        (TMP/f"two{audit}.txt").write_text(out.stdout)
        for line in out.stdout.splitlines():
            l,c,cap,visits,joins,found,*counts = map(int,line.split())
            name = list(cells())[c].name+'-'+('EN','FI')[l]
            row = dict(cap=cap,visits=visits,joins=joins,found=found,E1=counts[:4],E4=counts[4:])
            if not cap:
                for panel in ('E1','E4'):
                    assert row[panel][0]==prior[name][panel][2]
                    assert row[panel][1]+row[panel][3]==sum(prior[name][panel][3:]),(name,panel,row,prior[name])
            if audit=='0':
                data[name] = row
            else:
                assert data[name]==row
            print(audit,name,cap,visits,joins,found,counts,flush=True)
        assert len(data)==24
        save('two',dict(cells=data,tests=tests,timings=timings,seconds=time.perf_counter()-start))
