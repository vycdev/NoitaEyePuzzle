from verify import build
from inputs import OUT,TMP,SEED,cells,books,save
from checks import encode,planted_key
from search import combine
from spacing import tiny
from itertools import permutations
import time,subprocess,random,json


def oracle(x,y,n):
    possible = list(permutations(range(n)))
    width,changed = 84,31
    count,fit = 0,0
    for a in x:
        for b in y:
            active = list(a.values())+list(b.values())
            if len(set(active))!=len(set(r for r,v in active)):
                continue
            count += 1
            width = min(width,len(set(active)))
            valid = []
            for p in possible:
                left = {p[c]:v for c,v in a.items()}
                if combine(left,b)[0] is not None:
                    valid.append(sum(p[c]!=c for c in a))
            if valid:
                fit += 1
                changed = min(changed,min(valid))
    return [-1 if width==84 else width,-1 if changed==31 else changed,count,fit]


def checks(exe):
    rng = random.Random(SEED)
    todo,expect = [],[]
    def add(l,c,sep,txt,x,y):
        todo.append(' '.join([str(l),str(c),str(len(x)),str(len(y)),str(sep),
                   ''.join(chr(65+k) for k in txt),
                   *[''.join(chr(33+k) for k in w) for w in (x,y)]]))
    for c,cell in enumerate(cells()):
        for trial in range(5):
            n = 4
            source = bytes(rng.choices(range(n-1),k=7))
            key = planted_key(rng,n)
            p = rng.sample(range(n),n)
            a,b = source[:2]+bytes([3])+source[2:5],source[3:]+bytes([3])
            x = encode(cell,a,key)
            alt = [{j:key[p[j]] for j in range(n)},key,planted_key(rng,n)][trial%3]
            y = encode(cell,b,alt)
            add(2,c,3,source,x,y)
            xx,yy = [tiny(cell,source,w,3,False)[1] for w in (x,y)]
            expect.append(oracle(xx,yy,n))
    for l,(_,book,_,_) in enumerate(books()):
        for c,cell in enumerate(cells()):
            sep = max(book)
            source = book.replace(bytes([sep]),b'')[:64]
            key = planted_key(rng,sep+1)
            p = rng.sample(range(sep+1),sep+1)
            other = {j:key[p[j]] for j in range(sep+1)}
            x = encode(cell,source[:23]+bytes([sep]),key)
            y = encode(cell,source[16:35]+bytes([sep]),other)
            add(l,c,sep,source,x,y)
    for audit in ('0','1'):
        lines = subprocess.check_output([exe,audit,'3'],cwd=TMP,text=True,
                                        input='\n'.join(todo)+'\n').splitlines()
        assert len(lines)==len(todo)
        for i,line in enumerate(lines):
            got = list(map(int,line.split()))[-4:]
            if i<len(expect):
                assert got==expect[i],(got,expect[i])
            else:
                assert got[-1]>0 and got[1]>=0
    return dict(tiny=len(expect),fit=sum(v[-1]>0 for v in expect),
                positive_cost=sum(v[1]>0 for v in expect),plants=len(todo)-len(expect))


if __name__=='__main__':
    exe = build('spacing')
    start = time.perf_counter()
    ctrl = checks(exe)
    print(ctrl,flush=True)
    data = {}
    spacing = json.loads((OUT/'spacing.json').read_text())['cells']
    for audit in ('0','1'):
        proc = subprocess.Popen([exe,audit,'2'],cwd=TMP,stdout=subprocess.PIPE,text=True)
        for line in proc.stdout:
            l,c,v,a,b,left,right,w,m,consistent,fit = map(int,line.split())
            name = list(cells())[c].name+'-'+('EN','FI')[l]
            fixed = spacing[name]['fixed']
            assert left==fixed[1] and right==fixed[4] and v==spacing[name]['visits']
            assert m!=0 and (m>0)==(fit>0)
            r = dict(left=left,right=right,width=w,renamed=m,consistent=consistent,fit=fit)
            if audit=='0':
                data[name] = r
            else:
                assert data[name]==r
            print(audit,name,w,m,consistent,fit,flush=True)
        assert proc.wait()==0 and len(data)==24
    save('rename',dict(cells=data,tests=ctrl,seconds=time.perf_counter()-start))
