from verify import build
from inputs import OUT,TMP,SEED,S,P,G,STOPS,books,cells,inv,save,replay,screen
from checks import encode,planted_key
import itertools,time,subprocess,random,json


def tables():
    menu = []
    with (TMP/'three.bin').open('wb') as f:
        for c in cells():
            name,orient,_ = c.name.split('-')
            state = S*pow(G,STOPS[name]+162,P)%P
            x,end = screen.fy(state,bytes(range(1,83)))
            assert list(x)==replay.shuffled(state,list(range(1,83)))
            row = b'\x00'+x
            if orient=='s':
                row = inv(row)
            identity = bytes(range(83))
            assert len(set(c.q+(row,identity)))==4
            menu.append([c,c._replace(q=c.q+(identity,)),c._replace(q=c.q+(row,))])
            for s in menu[-1]:
                f.write(s.deck+b''.join(s.q)+(b'' if len(s.q)==3 else identity))
    assert len({(s.frame,s.deck,tuple(sorted(s.q))) for line in menu for s in line})==36
    return menu


def controls(exe,menu):
    rng = random.Random(SEED)
    todo,expected = [],[]
    def add(l,c,law,sep,txt,avail,x,y,m,n):
        todo.append(' '.join([str(l),str(c),str(law),str(m),str(n),str(sep),str(avail),
                   ''.join(chr(65+k) for k in txt),
                   *[''.join(chr(33+k) for k in w) for w in (x,y)]]))
    total = 0
    for c,line in enumerate(menu):
        for law in (1,2):
            s = line[law]
            source = bytes([0,1,0,0,1,0,1,0,1,1,0])
            key = {0:(rng.randrange(38,60),2),1:(rng.randrange(61,83),rng.randrange(3))}
            x = encode(s,source[:6],key)
            y = encode(s,source[2:7],key)
            if c%2:
                y = encode(s,source[2:7],{0:key[1],1:key[0]})
            add(2,c,law,1,source,6,x,y,6,5)
            good = set()
            starts = [i for i in range(len(source)-5) if not i or source[i-1]]
            for a,b in itertools.permutations(range(1,83),2):
                for i,j in itertools.product(range(3),repeat=2):
                    total += 1
                    if s.deck[a]!=x[0] or x[0]!=y[0]:
                        continue
                    table = {0:(a,i),1:(b,j)}
                    left = [r for r in starts if encode(s,source[r:r+6],table)==x]
                    right = [r for r in starts if encode(s,source[r:r+5],table)==y]
                    good.update(itertools.product(left,right))
            expected.append(len(good))
    for l,(_,book,starts,_) in enumerate(books()):
        for c,line in enumerate(menu):
            source = book[starts[27]:starts[27]+64]
            key = planted_key(rng,max(book)+1)
            key[source[0]] = (key[source[0]][0],2)
            for law in (1,2):
                x = encode(line[law],source,key)
                for mode in (law,0):
                    add(l,c,mode,max(book),source,64,x,x,24,20)
                    expected.append(int(mode!=0))
    for a in ('0','1'):
        lines = subprocess.check_output([exe,a,'1'],cwd=TMP,input='\n'.join(todo)+'\n',text=True)
        got = [list(map(int,row.split())) for row in lines.splitlines()]
        assert len(got)==len(expected)
        for i,row in enumerate(got):
            assert row[3]==0
            assert row[10]==expected[i],(i,row[10],expected[i])
            if i>=24:
                assert row[12]==row[13]==expected[i]
    return dict(tiny=24,tables=total,plants=48,two_action_negatives=48)


if __name__=='__main__':
    exe = build('third')
    t = time.perf_counter()
    menu = tables()
    stats = controls(exe,menu)
    print(stats,flush=True)
    data = {}
    primary = json.loads((OUT/'full.json').read_text())['eyes']
    for audit in ('0','1'):
        proc = subprocess.Popen([exe,audit,'0'],cwd=TMP,stdout=subprocess.PIPE,text=True)
        for line in proc.stdout:
            l,c,j,cap,v,z,m,offsets,paths,b,pairs,ways,middle,final,*mass = map(int,line.split())
            original = menu[c][0].name+'-'+('EN','FI')[l]
            name = original+'-'+('two','idle','third')[j]
            row = dict(cap=cap,visits=v,joins=z,E1_max=m,E1_offsets=offsets,E1_paths=paths,
                       E4_joint_max=b,base=pairs,ways=ways,pairs40=middle,pairs64=final,mass=mass)
            if not j:
                prior = primary[original]['local'][0]
                assert m==prior['last'] and offsets==prior['starts']
                assert all(a<=b<=2*a for a,b in zip(mass,prior['offset_paths'][1:]))
            if audit=='0':
                data[name]=row
            else:
                assert row==data[name]
            print(audit,name,cap,v,z,m,offsets,paths,b,pairs,flush=True)
        assert not proc.wait() and len(data)==72
        save('third',dict(cells=data,tests=stats,seconds=time.perf_counter()-t))
