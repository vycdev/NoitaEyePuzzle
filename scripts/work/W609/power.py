"""Supplied synthetic packets. Never loads the Eye carriers."""
import itertools
import bisect
import json
import statistics
import subprocess
import time
from audit609 import destination
import screen as sc


def packets():
    for lang,verses in sc.books():
        for j,m in enumerate(sc.MENU):
            for case in range(1,17):
                r=sc.rng(f'K-{lang}-{j}',case)
                rows=[]
                attempts=[]
                for length in sc.LENGTHS:
                    n=length-1
                    end=list(itertools.accumulate(len(v)-n+1 for v in verses))
                    assert all(len(v)>=n for v in verses)
                    d=destination(n,sc.CUT,m[0])
                    for trial in range(1,50001):
                        i=r.randrange(end[-1])
                        b=bisect.bisect_right(end,i)
                        a=i-(end[b-1] if b else 0)
                        x=list(map(sc.A.index,verses[b][a:a+n]))
                        wire=sc.forward(x,sc.CUT,m)
                        if all(u!=v for u,v in zip([66]+wire,wire)):
                            assert sc.decode(wire,sc.CUT,m)==x and max(x)<30
                            assert all((wire[t]-m[2]*sc.CUT[(s if m[1]=='before' else t)%6])%83==x[s]
                                       for s,t in enumerate(d))
                            rows.append(wire)
                            attempts.append(trial)
                            break
                    else:
                        raise AssertionError(('cap',lang,j,case,n))
                yield lang,j,case,rows[4],attempts


def masks(rows):
    # Every bit represents one packet. For a fixed sign, offset and position
    # retain just the packets whose wire rank is in the proper cyclic interval.
    banks=[]
    for sign in (1,-1):
        bank=[]
        for step in range(26):
            allowed={(x+sign*step)%83 for x in range(30)}
            bank.append([sum(1<<j for j,y in enumerate(col) if y in allowed) for col in zip(*rows)])
        banks.append(bank)
    return banks


def oracle(k,banks):
    # 135 = 5*26 + 5. The last piece is always one piece after clipping
    # for the actual key, but other cuts can give several pieces in this tail.
    maps=[]
    for route in 'RS':
        d=destination(26,k,route)
        short=destination(5,k,route)
        maps.append([b+d[s] for b in range(0,130,26) for s in range(26)]+[130+t for t in short])
    full=(1<<256)-1
    def before(d,bank):
        value=full
        for s,t in enumerate(d):
            value &= bank[k[s%6]][t]
            if not value:
                break
        return value
    def after(bank):
        value=full
        for t in range(135):
            value &= bank[k[t%6]][t]
            if not value:
                break
        return value
    tail=[after(bank) for bank in banks]
    return [before(maps[0],bank) for bank in banks]+tail+[before(maps[1],bank) for bank in banks]+tail


def main():
    start=time.perf_counter()
    plants=list(packets())
    assert len(plants)==256
    print('plants',time.perf_counter()-start,flush=True)
    rows=[p[3] for p in plants]
    ks=[a+(25,) for a in itertools.combinations(range(25),5)]
    sample=set(sc.cuts())
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows+ks)
    raw=subprocess.check_output(['generated/work_W609/power'],input=inp.encode())
    assert len(raw)==len(ks)*256
    print('plus native',time.perf_counter()-start,flush=True)
    banks=masks(rows)
    exact=[0]*256
    random=[0]*256
    for i,k in enumerate(ks):
        expected=oracle(k,banks)
        block=raw[i*256:(i+1)*256]
        got=[0]*8
        for j,v in enumerate(block):
            if v:
                exact[j]+=1
                random[j]+=int(k in sample)
                for h in range(8):
                    if v>>h&1:
                        got[h]|=1<<j
        assert got==expected
        if k==sc.CUT:
            actual=block
    report=[]
    for j,(lang,m,case,y,tries) in enumerate(plants):
        assert actual[j]>>m&1
        report.append([lang,m,case,tries,actual[j],exact[j],random[j]])
    for lang in ['EN','FI','both']:
        data=[row for row in report if row[0]==lang or lang=='both']
        print(lang,'draws',sum(sum(v[3]) for v in data),'max',max(max(v[3]) for v in data),
              'exact passes',sum(v[5]/53130<=.025 for v in data),
              'sample passes',sum(v[6]<=1 for v in data),
              'ties',sum(bool(v[4]//16 and v[4]%16) for v in data))
        for m in range(8):
            part=[v for v in data if v[1]==m]
            scores=[v[5] for v in part]
            print(m,min(scores),statistics.median(scores),max(scores),
                  sum(bool(v[4]//16 and v[4]%16) for v in part))
    (sc.OUT/'power.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    print('total',time.perf_counter()-start)


if __name__=='__main__':
    main()
