"""Generate full reference and own cohorts. Save only glyphs and numbers."""
import json
import multiprocessing as mp
import time

from model import CELLS, TMP, L, W, build, encode, nc_key, save, scores, stream, check_plans, header, receipt


def label(cell):
    return '_'.join(map(str,cell))


def packet(cell,rng):
    m,lang,a = cell
    tx,k,pan,redraw = build(rng,lang,m)
    key = nc_key(len(L.TEXT[lang][1]),rng,a/100)
    rows = encode(tx,key)
    return rows,tx,key,k,pan,redraw


def sample(cell):
    name = label(cell)
    begin = time.monotonic()
    stats = []
    summary = {}
    files = []
    for split,n in [('ref',10000),('own',500)]:
        rng = stream(split,*cell)
        failures = redraws = high = 0
        path = TMP/(name+'_'+split+'.bin')
        stats = []
        with path.open('wb') as f:
            for i in range(n):
                rows,tx,key,k,pan,redraw = packet(cell,rng)
                assert all(not W.has_double(r) for r in rows)
                f.write(b''.join(bytes(r[1:]) for r in rows))
                stats.append((*scores(rows),*k))
                failures+=pan
                redraws+=redraw
                high=max(high,redraw)
        summary[split]=dict(n=n,panel_fail=failures,packet_redraw=redraws,max_redraw=high)
        dest = path.with_suffix('.json')
        dest.write_text(json.dumps(stats,separators=(',',':')))
        files.extend([path,dest])
    return name,dict(**summary,files={p.name:receipt(p) for p in files},seconds=round(time.monotonic()-begin,3))


def validate():
    header()
    check_plans()
    for lang in ('EN','FI'):
        rng = stream('source',lang)
        direct = stream('source',lang)
        for i in range(100):
            tx,k,pan,_ = build(rng,lang,'P')
            old,ks,redraw = L.plaintext(direct,lang,'P')
            assert tx==old and (*k,1)==ks and pan==redraw and rng.getstate()==direct.getstate()
    print('200 P packets with identical source draws and RNG states',flush=True)


if __name__=='__main__':
    begin = time.monotonic()
    validate()
    out = {}
    with mp.Pool(2) as pool:
        for name,summary in pool.imap_unordered(sample,CELLS):
            print(name,summary['ref'],summary['seconds'],flush=True)
            out[name]=summary
    save('generation',dict(seconds=round(time.monotonic()-begin,3),samples=out,
                           matched_original_P=200))
