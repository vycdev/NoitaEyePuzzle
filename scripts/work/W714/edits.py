from verify import build
from inputs import OUT,TMP,SEED,cells,books,save
from checks import encode,planted_key
from search import Position,Budget,combine
import json
import random
import time
import subprocess
import itertools


def distance(a,b):
    v = list(range(len(b)+1))
    for x in a:
        w = [v[0]+1]
        for j,y in enumerate(b):
            w.append(min(w[-1]+1,v[j+1]+1,v[j]+(x!=y)))
        v = w
    return v[-1]


def truth(cell,text,sep,avail,wire):
    def possible(w):
        n = len(w)
        m = Position(cell,Budget())
        plain = [text[i:i+l] for i in range(len(text)-avail+1) if not i or text[i-1]==sep
                 for l in (n-1,n,n+1)]
        return [k for cand in itertools.product(range(sep+1),repeat=n)
                if min(distance(cand,j) for j in plain)<=1
                for k,d in m.extend(w,cand,0,0,n,m.start,{})]
    x,y = map(possible,wire)
    return int(any(combine(a,b)[1]=='ok' for a in x for b in y))


def checks(exe):
    rng = random.Random(SEED)
    todo,expect = [],[]
    def add(l,c,sep,source,avail,wire):
        todo.append(' '.join([str(l),str(c),*map(lambda w:str(len(w)),wire),str(sep),str(avail),
                     ''.join(chr(x+65) for x in source),*[''.join(chr(x+33) for x in w) for w in wire]]))
    for c,cell in enumerate(cells()):
        for trial in range(6):
            sep = 2
            s = bytes(rng.choices(range(2),k=3)+[sep]+rng.choices(range(2),k=6))
            k = planted_key(rng,3)
            x,y = s[:5],s[4:8]
            if trial%3==0:
                x = bytes([1-x[0]])+x[1:]
                y = y[:2]+y[3:]+s[8:9]
            elif trial%3==1:
                x,y = bytes(rng.choices(range(3),k=5)),bytes(rng.choices(range(3),k=4))
            a,b = encode(cell,x,k),encode(cell,y,k if trial<3 else planted_key(rng,3))
            add(2,c,sep,s,6,[a,b])
            expect.append(truth(cell,s,sep,6,[a,b]))
    for l,(lang,book,starts,_) in enumerate(books()):
        sep = max(book)
        for c,cell in enumerate(cells()):
            key = planted_key(rng,sep+1)
            texts = []
            for t,n in enumerate((24,20)):
                i = starts[t+30]
                j = 0 if c<6 else n-1
                k = (c+t)%3
                w = list(book[i:i+n+1-k])
                if k==0:
                    w.pop(j)
                if k==1:
                    w[j]=(w[j]+1)%(sep+1)
                if k==2:
                    w.insert(j,sep)
                assert len(w)==n
                texts.append(encode(cell,w,key))
            add(l,c,sep,book[:starts[32]+64],64,texts)
            expect.append(1)
    for audit in ('0','1'):
        rows = subprocess.check_output([exe,audit,'1'],cwd=TMP,input='\n'.join(todo)+'\n',text=True)
        got = [int(line.split()[4]) for line in rows.splitlines()]
        assert got==expect,[(i,u,v) for i,(u,v) in enumerate(zip(got,expect)) if u!=v]
    return dict(tiny=len(expect)-24,yes=sum(expect)-24,no=expect.count(0),bilingual=24)


if __name__=='__main__':
    exe = build('edits')
    start = time.perf_counter()
    tests = checks(exe)
    print(tests,flush=True)
    primary = json.loads((OUT/'full.json').read_text())['eyes']
    rows = {}
    for audit in ('0','1'):
        proc = subprocess.Popen([exe,audit,'0'],cwd=TMP,stdout=subprocess.PIPE,text=True)
        for line in proc.stdout:
            l,c,visits,joins,yes,*rest = map(int,line.split())
            name = list(cells())[c].name+'-'+('EN','FI')[l]
            r = dict(visits=visits,joined=yes,E1=rest[:6],E4=rest[6:])
            assert all(rest[p*6+2]==st['hits'] for p,st in enumerate(primary[name]['local']))
            if audit=='0':
                rows[name] = r
                r['joins'] = [joins]
            else:
                assert rows[name]==dict(r,joins=rows[name]['joins'])
                rows[name]['joins'].append(joins)
            print(audit,name,visits,joins,yes,rest,flush=True)
        assert proc.wait()==0 and len(rows)==24
    save('edits',dict(cells=rows,tests=tests,seconds=time.perf_counter()-start,
                      fields='alignments paths unchanged skip replace insert'))
