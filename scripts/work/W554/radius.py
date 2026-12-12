"""Check the coordinated edit bound against linked scoring and literal selection."""
import math
import resource
import subprocess
import time
from draws import *

LANGS = ['EN','FI']


def total(wire,s,l,h,tables):
    text = audit.invert(wire,(s,h))
    return math.fsum(running.term(q,running.PALETTES[LANGS[l]],tables[LANGS[l]])
                     for b in text for q in zip(b,b[1:],b[2:],b[3:]))


def main():
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    cases = generate(books,'development',False)
    dev = read(OUT/'development.json')['cases']
    data = []
    refs = []
    for l in LANGS:
        data.append(len(counts[l]))
        for row in counts[l]:
            data.extend(row)
    for c,r in zip(cases,dev):
        o = r['results'][0]['offer']
        s,h = o['key']
        assert s==c['key'][0]
        refs.append((s,LANGS.index(o['language']),h))
        data.extend(refs[-1])
        for b in c['wire']:
            data.extend([len(b)]+b)
    raw = subprocess.check_output([BULK/'radius'],input=' '.join(map(str,data)),text=True)
    lines = iter(raw.splitlines())
    rows = []
    for c,ref in zip(cases,refs):
        original = c['wire']
        err = 0
        n = 0
        for b in range(9):
            tag,i,t,z,*vals = next(lines).split()
            assert tag=='sample' and int(i)==b and len(vals)==1856
            w = original[b][:]
            w[int(t)] = int(z)
            for s in running.ORDERS:
                for l in range(2):
                    for h in range(29):
                        expected = total([w],s,l,h,tables)
                        err = max(err,abs(float(vals[((s-1)*2+l)*29+h])-expected))
            tag,num = next(lines).split()
            assert tag=='n'
            n += int(num)
        bounds = []
        for k in range(10):
            tag,a,d,*parts = next(lines).split()
            assert tag=='bound' and int(a)==k
            r = list(map(int,parts))
            rival,edits = r[:3],[r[j:j+3] for j in range(3,len(r),3)]
            assert len(set(m[0] for m in edits))==len(edits)<=k
            wire = [b[:] for b in original]
            for i,t,z in edits:
                assert t>0 and wire[i][t]!=z
                wire[i][t]=z
            packet_shape(wire,full=False)
            diff = total(wire,*rival,tables)-total(wire,*ref,tables)
            err = max(err,abs(diff-float(d)))
            row = dict(k=k,gap=float(d),rival=rival,edits=edits,full=samples.full(wire))
            if row['full']:
                out = running.solve(wire,tables)
                audit.verify(wire,out,replay)
                row.update(winners=out['winners'],flip=bool(out['offer'] and
                           out['offer']['key'][0]!=ref[0]))
            bounds.append(row)
        assert err<1e-7
        lower = max(r['k'] for r in bounds if r['gap'] < -1e-7)
        upper = min((len(r['edits']) for r in bounds if r.get('flip')),default=None)
        assert upper is None or lower<upper
        print(ref,lower,upper,err,flush=True)
        rows.append(dict(reference=ref,n=n,error=err,bounds=bounds,safe=lower,flip=upper))
    assert next(lines,None) is None
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(OUT/'radius.json',dict(cpu=time.process_time()-start,
        child_cpu=usage.ru_utime+usage.ru_stime,cases=rows))


if __name__=='__main__':
    main()
