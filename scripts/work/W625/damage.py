"""Supply controls and E to the two exact recurrences in distance.c."""
import itertools
import json
import subprocess
import time

from screen import ALPHABET, BULK, GOOD, LENGTHS, MENU, OUT, book, decode, encode, physical


def run(cases):
    lines=[]
    for key,wire in cases:
        fields=[*key[:4],int(key[4]=='P'),len(wire),*wire]
        lines.append(' '.join(map(str,fields)))
    raw=subprocess.check_output([BULK/'distance'],input='\n'.join(lines)+'\n',text=True)
    records=[list(map(int,l.split())) for l in raw.splitlines()]
    assert len(records)==len(cases) and all(len(r)==3 for r in records)
    return records


def brute(key,wire):
    # All two-cell plaintexts on each permitted palette.
    def cost(plain):
        return sum(x!=y for x,y in zip(encode(plain,key),wire))
    return [min(map(cost,itertools.product(palette,repeat=2)))
            for palette in (range(30),GOOD,GOOD)]


def aggregate(records):
    out=[]
    for f in ('P','C','PC'):
        rows=[(i,r) for i,r in enumerate(records) if MENU[i][-1] in f]
        def summarize(vals):
            v=min(vals)
            return [v,[i for (i,r),x in zip(rows,vals) if x==v]]
        out.append(dict(feedback=f,total=summarize([sum(r) for i,r in rows]),
                        three=summarize([sum(sorted(r)[:3]) for i,r in rows]),
                        individual=min(min(r) for i,r in rows),
                        printed=[(i,sum(r),sum(sorted(r)[:3])) for i,r in rows if i<4]))
    return out


def main():
    start=time.monotonic()
    assert GOOD==set(range(30))|set(range(68,83))
    tiny=[(k,bytes([66,(j*7)%83])) for j,k in enumerate(MENU)]
    assert run(tiny)==[brute(*v) for v in tiny]
    checks=[]
    for lang in ['EN','FI']:
        rows=list(book(lang))
        for j,k in enumerate(MENU):
            src=rows[j][:LENGTHS[j%9]-1]
            clean=encode(src,k)
            changed=encode([ALPHABET.index('!')],k)+clean[1:]
            assert decode(changed,k)[0] not in GOOD
            checks.extend([(k,clean),(k,changed)])
    tested=run(checks)
    for clean,corrupt in zip(tested[::2],tested[1::2]):
        assert clean==[0,0,0] and corrupt[:2]==[1,1] and corrupt[2] in [0,1]
    # At n=10 one outsider is allowed. At n=9 the same outsider costs one.
    pairs=[(k,encode([0]*(n-1)+[30],k)) for k in MENU for n in (9,10)]
    assert run(pairs)==[[1,1,1],[1,1,0]]*48
    print('controls',len(tiny)+len(checks)+len(pairs),time.monotonic()-start,flush=True)
    eyes=physical()[0]
    values=run([(k,w) for k in MENU for w in eyes])
    result={}
    for col,name in enumerate(['uppercase','letters','ninety']):
        rows=[[v[col] for v in values[j:j+9]] for j in range(0,len(values),9)]
        summary=aggregate(rows)
        print(name,summary)
        result[name]=dict(rows=rows,summary=summary)
    result['seconds']=time.monotonic()-start
    print(result['seconds'])
    (OUT/'damage.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
