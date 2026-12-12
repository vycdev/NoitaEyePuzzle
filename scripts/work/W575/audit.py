"""Small exhaustive check of parity boundaries and compact results."""
from itertools import product
from time import monotonic
import hashlib
from screen import OUT,TMP,code,tokens,scan,replay,pack,json,MODES,eyes
from structure import partitions


def check():
    bank=[''.join(x) for x in product('AB',repeat=8)]
    tests=list(partitions(5))
    counts={}
    for rule in ('OP','UP','OC','UC'):
        m='ENF'+rule
        hits={p:[] for p in tests}
        for r,s in enumerate(bank):
            for k in range(3):
                pattern=tuple(code(tokens(s[k:k+6],m)))
                hits[pattern].append(8*r+k)
        assert replay([pack(bank,m,tests)])==[list(hits.values())]
        filtered=[p for p in tests if len(set(p))<len(p)]
        for p,row in zip(filtered,scan(bank,m,filtered)):
            assert row[-1]==hits[p]
        counts[rule]=[len(tests),len(filtered),sum(map(len,hits.values()))]
    return counts


def audit():
    start=monotonic()
    report={'parity':check()}
    raw=json.loads((OUT/'screen.json').read_text())
    assert len(raw['scans'])==40 and all(len(raw['controls'][m])==24 for m in MODES)
    targets=eyes()
    distance=json.loads((OUT/'distance.json').read_text())
    totals=[]
    for rep in raw['scans']:
        assert list(rep)==MODES
        total=0
        for m,rows in rep.items():
            assert len(rows)==len(targets)==9
            for i,(row,t) in enumerate(zip(rows,targets)):
                assert row[0]==sum(length-len(t) for _,length in raw['books'][m[:2]])
                assert row[2:]==[0,[]]
                total+=row[0]
                if m[-1]=='P':
                    assert sum(distance[m][i])==row[0]
        totals.append(total)
    assert len(set(totals))==1
    report.update(printed=totals[0],null=sum(totals[1:]))
    for rule in 'OU':
        minima={m:[next(i for i,v in enumerate(row) if v) for row in distance[m]]
                for m in MODES if m.endswith(rule+'P')}
        bounds=list(map(min,zip(*minima.values())))
        report[rule]=dict(minima=minima,bounds=bounds,signs=sum(bounds),
                          letters=sum((x+1)//2 for x in bounds))
    report['compiled']={str(TMP/x):[len(b),hashlib.sha256(b).hexdigest()]
                        for x in ('tree','rolling','pieces','distance','compress') for b in [(TMP/x).read_bytes()]}
    report['seconds']=monotonic()-start
    print(report)
    (OUT/'audit.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    audit()
