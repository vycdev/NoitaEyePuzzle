from verify import build
from inputs import OUT,TMP,SEED,cells,books,save
from checks import encode,planted_key
from search import Position,Budget,combine
import json,time,subprocess,random


def exact(cell,text,x,y):
    # Enumerate both offsets independently at every possible cut.
    m = Position(cell,Budget())
    def pieces(n):
        return {text[i:i+n] for i in range(len(text)-n+1)}
    left = {u+v for i in range(1,len(x)) for u in pieces(i) for v in pieces(len(x)-i)}
    def keys(w,words):
        return [k for p in words for k,_ in m.extend(w,p,0,0,len(w),m.start,{})]
    yy = keys(y,pieces(len(y)))
    return int(any(combine(a,b)[1]=='ok' for a in keys(x,left) for b in yy))


def controls(exe):
    rng = random.Random(SEED)
    todo,expect = [],[]
    def add(l,c,sep,txt,x,y):
        todo.append(' '.join([str(l),str(c),str(len(x)),str(len(y)),str(sep),
                   ''.join(chr(65+k) for k in txt),
                   *[''.join(chr(33+k) for k in w) for w in (x,y)]]))
    for c,cell in enumerate(cells()):
        for trial in range(6):
            txt = bytes(rng.choices(range(3),k=10))
            key = planted_key(rng,3)
            cut = trial%5+1
            a = txt[:cut]+txt[cut+3:9]
            b = txt[2:7]
            x = encode(cell,a,key)
            y = encode(cell,b,key if trial%2 else planted_key(rng,3))
            add(2,c,2,txt,x,y)
            expect.append(exact(cell,txt,x,y))
    for l,(_,book,starts,_) in enumerate(books()):
        for c,cell in enumerate(cells()):
            sep = max(book)
            key = planted_key(rng,sep+1)
            txt = book[:128]
            t = (c*7)%23+1
            i = next(i for i in range(30) if txt[i+t-1] in txt[53:77-t])
            x = encode(cell,txt[i:i+t]+txt[53:77-t],key)
            y = encode(cell,txt[22:42],key)
            add(l,c,sep,txt,x,y)
            expect.append(1)
    for audit in ('0','1'):
        rows = subprocess.check_output([exe,audit,'1'],cwd=TMP,input='\n'.join(todo)+'\n',text=True)
        got = [int(line.split()[-1]) for line in rows.splitlines()]
        assert got==expect,[(i,u,v) for i,(u,v) in enumerate(zip(got,expect)) if u!=v]
    return dict(tiny=len(expect)-24,yes=sum(expect)-24,no=expect.count(0),bilingual=24)


if __name__=='__main__':
    exe = build('splice')
    start = time.perf_counter()
    tests = controls(exe)
    print(tests,flush=True)
    data = {}
    wider = json.loads((OUT/'expanded.json').read_text())['local']
    for audit in ('0','1'):
        proc = subprocess.Popen([exe,audit,'0'],cwd=TMP,stdout=subprocess.PIPE,text=True)
        for line in proc.stdout:
            l,c,cap,v,z,paths,longest,eligible,ways,frags,found = map(int,line.split())
            name = list(cells())[c].name+'-'+('EN','FI')[l]
            assert paths==wider[name+'-0-1-0'][3]
            row = dict(cap=cap,visits=v,joins=z,E4=paths,depth=longest,
                       width_pass=eligible,histories=ways,long_piece=frags,joined=found)
            if audit=='0':
                data[name]=row
            else:
                assert row==data[name]
            print(audit,name,cap,v,paths,longest,eligible,ways,frags,found,flush=True)
        assert not proc.wait() and len(data)==24
    save('splice',dict(cells=data,tests=tests,seconds=time.perf_counter()-start))
