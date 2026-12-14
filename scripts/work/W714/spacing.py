from verify import build
from inputs import OUT,TMP,SEED,cells,books,save
from checks import encode,planted_key
from search import Position,Budget,combine
import json
import random
import time
import subprocess


def tiny(cell,source,wire,sep,free):
    """Enumerate all bit masks over the positions, then try the resulting texts."""
    n = len(wire)
    cnt = distinct = plain = 0
    hits = []
    machine = Position(cell,Budget(),free)
    for mask in range(1<<n):
        width = n-bin(mask).count('1')
        for i in range(len(source)-width+1 if width else 1):
            it = iter(source[i:])
            word = bytes(sep if mask>>t&1 else next(it) for t in range(n))
            ways = 0
            for key,pos in machine.extend(wire,word,0,0,n,machine.start,{}):
                ways += 1
                hits.append(key)
            cnt += ways
            distinct += ways!=0
            if not mask:
                plain += ways
    return [distinct,cnt,plain],hits


def check(exe):
    rng = random.Random(SEED)
    tasks,expected = [],[]
    def add(l,c,sep,source,wire):
        tasks.append(' '.join([str(l),str(c),*map(lambda w:str(len(w)),wire),str(sep),
                     ''.join(chr(x+65) for x in source),*[''.join(chr(x+33) for x in w) for w in wire]]))
    for c,cell in enumerate(cells()):
        for trial in range(4):
            sep=3
            source = bytes(rng.choices(range(sep),k=7))
            key = planted_key(rng,4)
            x,y = source[:4],source[3:]
            texts = [bytes([3])+x[:1]+bytes([3,3])+x[1:],y+bytes([3])]
            if trial==2:
                texts = [bytes([3]*7),bytes([3]*6)]
            a,b = [encode(cell,t,key) for t in texts]
            if trial in (1,3):
                b = encode(cell,texts[1],planted_key(rng,4))
            add(2,c,sep,source,[a,b])
            row = []
            for free in (0,1):
                u,xx = tiny(cell,source,a,sep,free)
                v,yy = tiny(cell,source,b,sep,free)
                row += u+v+[int(any(combine(p,q)[1]=='ok' for p in xx for q in yy))]
            expected.append(row)
    for l,(lang,book,starts,_) in enumerate(books()):
        sep = max(book)
        source = book.replace(bytes([sep]),b'')[:72]
        for c,cell in enumerate(cells()):
            key = planted_key(rng,sep+1)
            texts = [bytes([sep])*2+source[:15]+bytes([sep])+source[15:20]+bytes([sep]),
                     source[38:45]+bytes([sep])*3+source[45:55]]
            add(l,c,sep,source,[encode(cell,t,key) for t in texts])
    for audit in ('0','1'):
        rows = subprocess.check_output([exe,audit,'1'],cwd=TMP,input='\n'.join(tasks)+'\n',text=True)
        assert len(rows.splitlines())==len(tasks)
        for i,line in enumerate(rows.splitlines()):
            row = list(map(int,line.split()))[5:-1]
            if i<len(expected):
                assert row==expected[i],(row,expected[i])
            else:
                assert row[6]==row[13]==1
    return dict(tiny=len(expected),plants=len(tasks)-len(expected))


def main():
    exe = build('spacing')
    start = time.perf_counter()
    controls = check(exe)
    print(controls,flush=True)
    wider = json.loads((OUT/'expanded.json').read_text())['local']
    rows = {}
    for audit in ('0','1'):
        proc = subprocess.Popen([exe,audit,'0'],cwd=TMP,stdout=subprocess.PIPE,text=True)
        for line in proc.stdout:
            l,c,visits,a,b,*rest = map(int,line.split())
            name = list(cells())[c].name+'-'+('EN','FI')[l]
            joins = rest.pop()
            r = dict(visits=visits,last=[a,b],fixed=rest[:7],free=rest[7:])
            if audit=='0':
                rows[name] = r
                r['joins'] = [joins]
            else:
                assert rows[name]==dict(r,joins=rows[name]['joins'])
                rows[name]['joins'].append(joins)
            for f,group in enumerate(('fixed','free')):
                for p in (0,1):
                    assert r[group][3*p+2]==wider[f'{name}-1-{p}-{f}'][3]
            print(audit,name,visits,a,b,*rest,joins,flush=True)
        assert proc.wait()==0 and len(rows)==24
    save('spacing',dict(cells=rows,tests=controls,seconds=time.perf_counter()-start,
                        fields='E1 windows paths no_space_paths E4 windows paths no_space_paths joined'))


if __name__=='__main__':
    main()
