"""Read-only with respect to the selector and its records. Replay sealed witnesses."""
from collections import Counter
import csv
from decimal import Decimal, localcontext
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import ticket as t
import check


def geometry():
    data = t.read(t.JSON)['messages']
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    raw = [[] for _ in names]
    with t.CSV.open() as f:
        for record in csv.DictReader(f):
            i = names.index(record['message'])
            digits = record['digits_base5']
            assert len(digits)==3 and len(raw[i])==int(record['index'])
            assert int(digits,5)==int(record['value'])
            raw[i].append((int(record['row_pair']),record['type'],int(digits,5)))
    return [(data[n],cells) for n,cells in zip(names,raw)]


def physical(packet,wire):
    assert len(packet)==len(wire)==9
    for (m,cells),b in zip(packet,wire):
        # Frame comes from the stream. Each encrypted number is split afresh.
        stream = m['rendered_stream'].rstrip('5').split('5')
        frame = int(stream[0][:2]+stream[1][0],5)
        raw = [frame]+b
        assert raw==m['values'] and len(raw)==len(cells)
        pos = {}
        offsets = Counter()
        for i,(label,(pair,direction,stored)) in enumerate(zip(raw,cells)):
            assert label==stored
            k = offsets[pair]
            offsets[pair] += 1
            r,c = pair*2,3*(k//2)
            if k%2:
                assert direction=='down'
                coords = [(r+1,c+2),(r+1,c+1),(r,c+2)]
            else:
                assert direction=='up'
                coords = [(r,c),(r,c+1),(r+1,c)]
            assert list(map(list,coords))==m['trigrams'][i]['coordinates']
            for place,unit in zip(coords,(25,5,1)):
                assert place not in pos
                pos[place] = (label//unit)%5
        assert pos=={(r,c):int(x) for r,row in enumerate(stream) for c,x in enumerate(row)}
        assert pos=={(g['row'],g['col']):g['orientation'] for g in m['glyphs']}


def exact_score(text,books,lang):
    width = {'EN':26,'FI':29}[lang]
    qfreq,cfreq = Counter(),Counter()
    for i in range(1,17):
        b = books[lang][i]
        for j in range(len(b)-3):
            qfreq[b[j:j+4]] += 1
            cfreq[b[j:j+3]] += 1
    numer = denom = count = 1
    for b in text:
        for j in range(3,len(b)):
            quad = bytes(b[j-3:j+1])
            count += 1
            if max(quad) >= width:
                denom *= 10**9
            else:
                numer *= qfreq[quad]+1
                denom *= cfreq[quad[:3]]+width
    assert count-1==1000
    with localcontext() as ctx:
        ctx.prec = 60
        return (Decimal(numer).ln()-Decimal(denom).ln())/1000


def main():
    start = time.monotonic()
    seal = t.read(t.OUT/'seal.json')
    assert seal['attempt']==t.pin(t.OUT/'attempt.json')
    assert seal['output']==t.pin(t.OUT/'output.json')
    checks = t.read(t.OUT/'attempt.json')['checks']
    for name,p in checks['files'].items():
        assert t.pin(t.ROOT/name)==p
    assert checks['prior']['freeze']==t.pin(t.OLD/'freeze.json')
    pins = t.read(t.OLD/'freeze.json')['pins']
    for name,p in pins['files'].items():
        assert t.pin(t.ROOT/name)==p
    import gate,model
    books = gate.samples.audit_books()
    counts = gate.samples.counts_for(books)
    assert t.sha(model.dumps(counts))==pins['counts']
    packet = geometry()
    w = [[x[2] for x in cells[1:]] for m,cells in packet]
    assert t.sha(model.dumps(w))==checks['wire']
    assert t.sha(model.dumps(dict(wire=w,counts=counts)))==checks['stdin']
    out = t.read(t.OUT/'output.json')
    assert out['offer'] is None and out['winners']==[[68,34,h] for h in range(29)]
    records = check.verify(w,out,counts)
    tails = set()
    for item in records:
        text = check.invert(w,item['key'])
        tails.add(tuple(bytes(b[1:]) for b in text))
        physical(packet,check.emit(text,item['key']))
    assert len(tails)==1
    # Compute products over the common suffix and nine constant penalties.
    suffix, = tails
    opening = [list(row[:3]) for row in suffix]
    assert all(max(x)>=29 for x in opening)
    # Sentinel 82 ensures the nine opening terms are constant, no head chosen.
    product = {lang:exact_score([bytes([82])+row for row in suffix],books,lang)
               for lang in ('EN','FI')}
    errors = [abs(float(product[l])-r['scores'][l]) for l in product for r in records]
    assert max(errors)<1e-12
    report = dict(utc=model.utc(),seal=t.pin(t.OUT/'seal.json'),code=t.pin(Path(__file__)),
                  witnesses=len(records),bodies=len(records)*9,openings_without_head=opening,
                  common_suffixes=len(tails),constant_opening_terms=9,
                  per_body_nonletters=records[0]['nonletters'],invalid=records[0]['invalid'],
                  scores=records[0]['scores'],log_product={k:str(v) for k,v in product.items()},
                  max_abs_error=max(errors),elapsed=time.monotonic()-start)
    print(report)
    path = t.OUT/'replay.json'
    if path.exists():
        saved = t.read(path)
        for k in ('elapsed','utc'):
            report.pop(k)
            saved.pop(k)
        assert saved==report
    else:
        model.write(path,report)


if __name__=='__main__':
    main()
