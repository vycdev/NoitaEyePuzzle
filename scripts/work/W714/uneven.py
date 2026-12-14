from verify import build
from inputs import OUT,TMP,SEED,cells,books,save
from checks import encode,planted_key
from search import Position,Budget,combine
from edits import distance
import itertools,time,subprocess,random,json


def oracle(cell,source,a,b,sep,avail):
    def possible(w,d):
        n = len(w)
        m = Position(cell,Budget())
        plain = [source[i:i+l] for i in range(len(source)-avail+1) if not i or source[i-1]==sep
                 for l in range(n-d,n+d+1)]
        return [k for cand in itertools.product(range(sep+1),repeat=n)
                if any(distance(cand,j)<=d for j in plain)
                for k,v in m.extend(w,cand,0,0,n,m.start,{})]
    x,y = possible(a,1),possible(b,3)
    return int(any(combine(p,q)[1]=='ok' for p in x for q in y))


def checks(exe):
    rng = random.Random(SEED)
    todo,expect = [],[]
    def add(l,c,sep,txt,avail,x,y):
        todo.append(' '.join([str(l),str(c),str(len(x)),str(len(y)),str(sep),str(avail),
                   ''.join(chr(65+k) for k in txt),
                   *[''.join(chr(33+k) for k in w) for w in (x,y)]]))
    for c,cell in enumerate(cells()):
        for trial in range(4):
            txt = bytes(rng.choices(range(2),k=3)+[2]+rng.choices(range(2),k=8))
            key = planted_key(rng,3)
            x = encode(cell,txt[:4]+bytes([1-txt[4]]),key)
            y = encode(cell,bytes(rng.choices(range(3),k=5)),key if trial%2 else planted_key(rng,3))
            add(2,c,2,txt,8,x,y)
            expect.append(oracle(cell,txt,x,y,2,8))
    for l,(_,book,starts,_) in enumerate(books()):
        for c,cell in enumerate(cells()):
            sep = max(book)
            key = planted_key(rng,sep+1)
            for m,n in [(20,24),(24,20)]:
                x = list(book[:m])
                x[c]=(x[c]+2)%(sep+1)
                j = starts[5]
                op = ('III','DDD','SSS','ISD','DDS','IIS')[c%6]
                y = list(book[j:j+n+op.count('D')-op.count('I')])
                for i,k in zip((0,8,16),op):
                    if k=='S':
                        y[i]=(y[i]+1)%(sep+1)
                    if k=='I':
                        y.insert(i,sep)
                    if k=='D':
                        y.pop(i)
                assert len(y)==n
                add(l,c,sep,book[:j+64],64,encode(cell,x,key),encode(cell,y,key))
                expect.append(1)
    for audit in ('0','1'):
        lines = subprocess.check_output([exe,audit,'1'],cwd=TMP,input='\n'.join(todo)+'\n',text=True)
        got = [int(line.split()[-1]) for line in lines.splitlines()]
        assert got==expect,[(i,u,v) for i,(u,v) in enumerate(zip(got,expect)) if u!=v]
    return dict(tiny=len(expect)-48,yes=sum(expect)-48,no=expect.count(0),bilingual=48)


if __name__=='__main__':
    exe = build('uneven')
    t = time.perf_counter()
    stats = checks(exe)
    print(stats,flush=True)
    data = {}
    primary = json.loads((OUT/'edits.json').read_text())['cells']
    clocks = []
    for audit in ('0','1'):
        start = time.perf_counter()
        path = TMP/('uneven'+audit+'.txt')
        with path.open('w') as stream:
            subprocess.run([exe,audit,'0'],cwd=TMP,stdout=stream,timeout=900,check=True)
        clocks.append(time.perf_counter()-start)
        for line in path.read_text().splitlines():
            l,c,p,cap,v,z,n,groups,bindings,leaves,rows,filters,approx,found = map(int,line.split())
            original = list(cells())[c].name+'-'+('EN','FI')[l]
            side = ('E1','E4')[p]
            name = original+'-'+side
            r = dict(cap=cap,visits=v,joins=z,input=n,groups=groups,bindings=bindings,
                     leaves=leaves,rows=rows,found=found)
            assert n==primary[original][side][1]
            assert z==approx
            if audit=='0':
                data[name]=r
                r['filters']=[filters]
            else:
                assert dict(r,filters=data[name]['filters'])==data[name]
                data[name]['filters'].append(filters)
            print(audit,name,cap,v,rows,filters,z,found,flush=True)
        assert len(data)==48
        save('uneven',dict(cells=data,tests=stats,timings=clocks,seconds=time.perf_counter()-t))
