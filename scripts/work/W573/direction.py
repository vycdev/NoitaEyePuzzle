"""Count all folded survivors and test two restrictions on read orientation."""
from states import old, time, sys, json, call, OUT, TMP, subprocess
import fold


def check(packet,m,d,j,k,table,roots):
    rows = []
    for p,(row,s) in enumerate(zip(packet,roots)):
        word = ''
        ends = []
        for t,g in enumerate(row):
            seen = g in row[:t]
            ends.append((j if seen else k)>>s&1)
            q = table[2*s+seen]
            word += 'FB'[q//m]
            s = q%m
        demands = old.w539.piles([row],word,83)
        if j<0:
            rows.extend(fold.folded(demands,83))
        else:
            for a,b,i,t,h in demands:
                if ends[t]:
                    a,b = 82-b,82-a
                rows.append((a,b,p,t,h))
    assert old.reverse([old.reverse_rows(rows)])[1]==d


def count(packet,m,cap,rev):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin = time.monotonic()
    ans = subprocess.run([str(TMP/'direction'),str(m),str(cap),str(rev)],
                         input=data,text=True,capture_output=True,check=True,timeout=900)
    result = dict(seconds=time.monotonic()-begin,H={},R={},W=[])
    for line in ans.stdout.splitlines():
        code,*values = line.split()
        v=list(map(int,values))
        if code=='W':
            check(packet,m,*v[:3],v[3:-9],v[-9:])
            result['W'].append(v)
        elif code in ('H','R'):
            result[code][v[0]]=v[1]
        else:
            result[code]=v
    assert sum(result['H'].values())==sum(result['R'].values())
    assert result['C'][1]==m**(2*m)
    return result


if __name__=='__main__':
    rev = int(sys.argv[1])
    packet = old.w539.eyes()
    report = {}
    for i in [0,1,2,3]:
        plant,sites,table,starts,bank = old.plant(i)
        assert count(plant,2,len(bank),rev)['P'][2]>0
    two = count(packet,2,33,rev)
    assert two['H']=={33:1024}
    report['2']=two
    for cap in (31,32):
        result = call(packet,3,cap,rev)
        print(cap,result['seconds'],result.get('bank'),flush=True)
        report[f'3-{cap}']=result
        if 'bank' in result:
            break
    for m in [4,5]:
        result = count(packet,m,30,rev)
        print(rev,m,result,flush=True)
        report[str(m)] = result
        (OUT/f'direction{rev}.json').write_text(json.dumps(report)+'\n')
