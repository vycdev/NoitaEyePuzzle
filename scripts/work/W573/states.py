"""Independent witness replay and exhaustive pass driver."""
import subprocess
import sys
from screen573 import old, time, json, OUT, TMP, random


def witness(packet,bank,table,roots):
    m = len(table)//2
    reads = []
    for row,s in zip(packet,roots):
        deck = [None]*83
        walk = []
        for g in row:
            seen = g in deck
            pos = next(i for i,x in enumerate(deck) if x==(g if seen else None)
                       and bank>>min(i,82-i)&1)
            q = table[2*s+seen]
            deck.pop(pos)
            deck.insert(0 if q<m else 82,g)
            s = q%m
            walk.append(pos)
        reads.append(walk)
    return reads


def call(packet,m,cap,rev):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    t = time.monotonic()
    ans = subprocess.run([str(TMP/'states'),str(m),str(cap),str(rev)],
                         input=data,text=True,capture_output=True,check=True,timeout=900)
    result = dict(seconds=time.monotonic()-t)
    for line in ans.stdout.splitlines():
        code,*values = line.split()
        v = list(map(int,values))
        if code=='Y':
            bank,tab,roots = v[0],v[1:-9],v[-9:]
            assert old.pop(bank)<=cap and len(tab)==2*m
            result.update(bank=bank,table=tab,starts=roots,
                          positions=witness(packet,bank,tab,roots))
        else:
            assert code=='C'
            result.update(graphs=v[0],weight=v[1],leaves=v[2],branches=v[3:])
    assert 'bank' in result or result['weight']==m**(2*m)
    return result


def control(rev):
    r = random.Random(57302)
    for m in range(1,6):
        table = [r.randrange(2*m) for _ in range(2*m)]
        bank = r.sample(range(42),27)
        packet = []
        for n in old.w539.LENGTHS:
            deck,row,s = list(range(83)),[],r.randrange(m)
            r.shuffle(deck)
            for i in range(n):
                d = r.choice(bank)
                g = deck.pop(r.choice([d,82-d]))
                q = table[2*s+(g in row)]
                deck.insert(0 if q<m else 82,g)
                s = q%m
                row.append(g)
            packet.append(row)
        assert 'bank' in call(packet,m,27,rev)


if __name__=='__main__':
    rev = int(sys.argv[1])
    control(rev)
    packet = old.w539.eyes()
    report = {}
    for m,cap in [(2,33),(2,32)]+[(s,k) for s in (3,4,5) for k in (30,27)]:
        if m>2 and cap==30 and any('bank' in v and old.pop(v['bank'])<=30 for v in report.values()):
            continue
        if cap==27 and f"{m}-30" in report and "bank" not in report[f"{m}-30"]:
            continue
        if cap==27 and any('bank' in v and old.pop(v['bank'])<=27 for v in report.values()):
            break
        result = call(packet,m,cap,rev)
        if m==2:
            assert ('bank' in result)==(cap==33)
        print(rev,m,cap,{k:v for k,v in result.items() if k!='positions'},flush=True)
        report[f'{m}-{cap}'] = result
        (OUT/f'states{rev}.json').write_text(json.dumps(report)+'\n')
