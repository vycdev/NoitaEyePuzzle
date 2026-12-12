"""Repeat the entire framing scan, retaining only aggregate controls."""
from trim import *
from collections import Counter


def sweep(src,y,mask):
    w=len(y)
    result=ints([0]*(2*w))
    TRIM.trim(mask,src.ends,len(src.ends),y,w,result)
    return result[:w],result[w:]


def fixed(packet,rep):
    rng=Random(seed('clock24',rep))
    for y in packet:
        z=list(y[23:])
        while True:
            rng.shuffle(z)
            if legal(z,y[22]):
                yield bytes(z)
                break


def part(lo,hi):
    t=perf_counter()
    head,packet,_=eyes()
    baseline=json.loads((OUT/'references.json').read_text())['draws']
    sources={l:Source(verse(l)) for l in BOOKS}
    data=[]
    for rep in range(lo,hi):
        row={}
        z=n1(head,packet,seed('N1',rep))
        suffix=list(fixed(packet,rep))
        for lang,src in sources.items():
            entry={}
            row[lang]=entry
            for arm,wire,mask in [('N1',z,src.mask),('words',packet,src.shuffle(seed('words-'+lang,rep)))]:
                front=[sweep(src,y,mask) for y in wire]
                entry[arm]=[]
                for i,ends in enumerate(zip(*front)):
                    assert all((f[0]==len(f))==bool(q[i]) for f,q in zip(ends,baseline[lang][arm][rep]))
                    summary=summarize(ends)
                    clock=sum(f[23]==len(f) for f in ends)
                    entry[arm].append([summary['total'] if summary else None,clock])
            entry['fixed']=[sum(v>0 for v in group) for group in zip(*src.scan(suffix)[0])]
        data.append(row)
        if rep%5==0 or rep==lo:
            print(rep,round(perf_counter()-t,2),flush=True)
            dump(f'trim-null-{lo}.json',dict(lo=lo,draws=data,seconds=perf_counter()-t))
    dump(f'trim-null-{lo}.json',dict(lo=lo,draws=data,seconds=perf_counter()-t))


def report():
    baseline=json.loads((OUT/'trim.json').read_text())
    rows=[]
    for lo in (0,100):
        part=json.loads((OUT/f'trim-null-{lo}.json').read_text())
        assert len(rows)==part['lo']
        rows.extend(part['draws'])
    assert len(rows)==199
    for lang in BOOKS:
        for i,k in enumerate(('pure','alternating')):
            obs=baseline[lang][k]['common']
            for arm in ('N1','words','fixed'):
                values=[row[lang][arm][i] for row in rows]
                if arm=='fixed': clocks=values
                else:
                    trims,clocks=zip(*values)
                    print(lang,k,arm,'trim',sum(v is not None and v<=obs['total'] for v in trims))
                print(lang,k,arm,'clock24',sum(v>=obs['clock24'] for v in clocks),Counter(clocks))


if __name__=='__main__':
    if len(sys.argv)>1: part(*map(int,sys.argv[1:]))
    else: report()
