"""One physical-symbol substitution and its isolated-rank counterpart."""
from draws import *
import subprocess
from collections import Counter

FIELDS="case odd wire full crosses cases immediate later end post errors any alpha near control".split()


def main():
    data=[]
    expected=Counter()
    supported=[0]*4
    for i,c in enumerate(generate(samples.audit_books(),'development',False)):
        for a,b in running.PAIRS:
            key=a,b,c['key'][2]
            wire=emit(c['plain'],key)
            if not samples.full(wire):
                continue
            supported[i]+=1
            assert wire==audit.forward(c['plain'],key)
            data.append(f'{i} {a} {b}')
            counts=Counter(sum(wire,[]))
            for x,row in zip(c['plain'],wire):
                data.append(' '.join(map(str,[len(row)]+x+row)))
                for t in range(1,len(row)):
                    forbidden={row[t-1],row[t],*row[t+1:t+2]}
                    expected[i,int(a!=2),int(counts[row[t]]>1)]+=83-len(forbidden)
    raw=subprocess.run([BULK/'edits'],input='\n'.join(data)+'\n',text=True,
                       check=True,capture_output=True)
    (BULK/"edits.txt").write_text(raw.stdout+raw.stderr)
    stats=[dict(zip(FIELDS,map(int,line.split()))) for line in raw.stdout.splitlines()]
    physical=Counter()
    for r in stats:
        if r['wire']:
            physical[r['case'],r['odd'],r['full']]+=r['cases']
        assert r['immediate']+r['later']+r['end']==r['cases']
        if not r['crosses']:
            assert r in stats and {**r,'wire':1-r['wire']} in stats
    assert +physical==+expected, (physical,expected)
    print(supported,raw.stderr)
    for odd in range(2):
        for arm in range(2):
            print(odd,arm,{k:sum(r[k] for r in stats if r['wire']==arm and r['odd']==odd and r['full'])
                           for k in FIELDS[5:]})
    write(OUT/'edits.json',dict(cpu=float(raw.stderr.split()[1]),stats=stats,supported=supported))

if __name__=='__main__':
    main()
