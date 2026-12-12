"""Small brute orientations, supplied walks and unrestricted clock tests."""
from states import old, time, sys, json, OUT, TMP, subprocess, random


def control():
    r = random.Random(57305)
    data,expected = [],[]
    for _ in range(256):
        edges = [(r.randrange(7),r.randrange(6),r.randrange(2)) for _ in range(r.randrange(1,32))]
        k = r.randrange(4)
        distinct = len({d for d,g,b in edges})
        best = min(len({(d,b^(w>>g&1)) for d,g,b in edges}) for w in range(64))
        expected.append(int(best<=distinct+k))
        data.append(f'{len(edges)} {k}\n'+''.join(f'{d} {g} {b}\n' for d,g,b in edges))
    raw = subprocess.check_output([str(TMP/'checkparity')],input=''.join(data),text=True)
    assert raw.splitlines()==[f'{b} {b}' for b in expected]
    return sum(expected)


def count(packet,m,cap,rev):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin = time.monotonic()
    ans = subprocess.check_output([str(TMP/'parity'),str(m),str(cap),str(rev)],
                                  input=data,text=True,timeout=900)
    result = dict(seconds=time.monotonic()-begin,H={},W=[])
    for line in ans.splitlines():
        code,*values = line.split()
        v=list(map(int,values))
        if code=='W':
            result['W'].append(v)
        elif code=='H':
            result['H'][str(v[0])]=v[1]
        else:
            result[code]=v
    assert result['C'][1]==m**(2*m)
    return result


if __name__=='__main__':
    rev=int(sys.argv[1])
    report=dict(small=control())
    for i in [0,1,2,3]:
        plant,sites,table,starts,bank = old.plant(i)
        # Check the supplied rule and depths without searching other laws.
        edges=[[],[],[]]
        mask=set()
        for p,(row,s) in enumerate(zip(plant,starts)):
            records=old.replay(row,table,s,p)[0]
            for a,b,_,t,h in records:
                if h>=0:
                    d=min(a,82-a)
                    mask.add(d)
                    if d!=41:
                        for k,g in enumerate([t,row[t],2*p+s]):
                            edges[k].append((d,g,int(a>41)))
                s=table[2*s+(h>=0)]%2
        data=''.join(f'{len(e)} {len(bank)-len(mask)}\n'+
                     ''.join(f'{d} {g} {b}\n' for d,g,b in e) for e in edges)
        assert subprocess.check_output([str(TMP/'checkparity')],input=data,text=True)=='1 1\n'*3
    packet=old.w539.eyes()
    for m in [4,5]:
        result=count(packet,m,30,rev)
        print(m,result,flush=True)
        other=json.loads((OUT/f'direction{rev}.json').read_text())
        assert result['H']==other[str(m)]['H']
        report[str(m)]=result
        (OUT/f'parity{rev}.json').write_text(json.dumps(report)+'\n')
