"""Brute controls and panel-level overrides."""
from pairs import *


def enumerate_faults(row,tag,limit=30):
    prefix=BIN/f'fault_{tag}_'
    paths=[Path(f'{prefix}{i}.bin') for i in range(3)]
    result=[]
    for rev in range(2):
        lines=subprocess.run([BIN/'fault','2',str(rev),str(limit),prefix],text=True,check=True,
                             input=' '.join(map(str,[len(row)]+list(row))),stdout=subprocess.PIPE,
                             timeout=600).stdout.splitlines()
        records=[]
        for i,path in enumerate(paths):
            total,best,passing,count=map(int,lines[i].split())
            assert total==256*math.comb(len(row),i)*3**i
            assert path.stat().st_size==16*count
            records.append(dict(total=total,minimum=best,passing=passing,cumulative=count,
                                sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        result.append((records,float(lines[-1])))
    assert result[0][0]==result[1][0]
    return dict(records=records,seconds=[s for _,s in result]),paths


def contents(path):
    b=path.read_bytes()
    return {int.from_bytes(b[j:j+16],'little') for j in range(0,len(b),16)}


def test():
    # Literal action replacements, including no-op replacements, at chosen clocks.
    for row in ([1,1,1],[1,2,1,2],[0,2,1,1,2],[1,2,1,3,2,3]):
        _,paths=enumerate_faults(row,'small')
        for k,path in enumerate(paths):
            masks=set()
            for tab in TABLES:
                for clocks in it.combinations(range(len(row)),k):
                    for steps in it.product(range(4),repeat=k):
                        replace=dict(zip(clocks,steps))
                        state=0
                        word=''
                        for t,g in enumerate(row):
                            v=replace.get(t,tab[2*state+(g in row[:t])])
                            word+='FB'[v//2]
                            state=v%2
                        masks.add(reduce_rows(w539.piles([row],word))[0])
            assert masks==contents(path)
    # Force two changes in supplied trajectories. Avoid enumerating 24 entire
    # low-demand catalogues by projecting to a short prefix containing both changes.
    for i in range(24):
        rng=seed('fault',i)
        bank=rng.sample(range(83),27+i%2*3)
        table=rng.choice(TABLES)
        state=rng.randrange(2)
        deck=list(range(83))
        rng.shuffle(deck)
        first=bank[0]
        j=deck.index(66)
        deck[first],deck[j]=66,deck[first]
        clocks=rng.sample(range(18),2)
        row=[]
        word=''
        for t in range(w539.LENGTHS[i%9]):
            x=first if t==0 else rng.choice([x for x in bank if deck[x]!=row[-1]])
            g=deck.pop(x)
            v=table[2*state+(g in row)]
            if t in clocks:v^=rng.randrange(1,4)
            state=v%2
            deck.insert(82 if v>=2 else 0,g)
            row.append(g)
            word+='FB'[v//2]
        rows=w539.piles([row],word)
        assert all(any(l<=x<=h for x in bank) for l,h,*_ in rows)
        _,paths=enumerate_faults(row[:18],'supply')
        assert reduce_rows(rows[:18])[0] in contents(paths[2])
    print('fault controls passed',flush=True)


def faults():
    test()
    packet=w539.eyes()
    receipts,files={},{}
    for p in (4,5):
        receipts[p],files[p]=enumerate_faults(packet[p],p)
        print(receipts[p],flush=True)
    joins=[]
    for k in range(3):
        joins.append(match(files[4][k],files[5][k],30,[0,1]))
    print(joins,flush=True)
    (OUT/'fault.json').write_text(json.dumps(dict(panels=receipts,joins=joins))+'\n')


if __name__=='__main__':faults()
