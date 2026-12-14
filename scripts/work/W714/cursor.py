from verify import build
from inputs import S,P,G,SEED,TMP,OUT,Cell,books,cells,inv,panels,save,screen,wires,replay,sha
from checks import planted_key,encode
from search import Index,test
import json
import random
import time
import subprocess
from collections import Counter


def bank():
    tables = {}
    seen = set()
    for stop in range(9,329):
        state = S*pow(G,stop,P)%P
        x,end = screen.fy(state,bytes(range(1,83)))
        assert end==state*pow(G,81,P)%P
        y = bytes(replay.shuffled(state,list(range(1,83))))
        assert x==y
        pair = b'\x00'+x,inv(b'\x00'+y)
        tables[stop] = pair
        seen.update(pair)
    assert len(seen)==640
    for name in ('gathers','scatters'):
        with (TMP/(name+'.bin')).open('wb') as f:
            for a,b in tables.values():
                f.write(a+b if name=='gathers' else b+a)
    return tables


def cell(tables,menu,base,stop,gap,bits,f):
    d = menu[(0 if base==9 else 4)+f].deck
    return Cell('expanded',1+2*f,d,(tables[stop][bits//2],tables[stop+81+gap][bits%2]))


def controls(exe,tables,menu):
    rng = random.Random(SEED)
    todo,truth = [],[]
    for l,(_,book,starts,_) in enumerate(books()):
        idx = Index(book,starts[:512])
        for stop,gap in [(9,0),(82,82),(83,0),(165,82)]:
            for bits in range(4):
                for f in (0,1):
                    s = cell(tables,menu,9 if stop==9 else 82,stop,gap,bits,f)
                    key = planted_key(rng,max(book)+1)
                    i,j = rng.sample(starts[:512],2)
                    a = encode(s,book[i:i+64],key)
                    for tp in (0,1):
                        b = encode(s,book[j:j+64],key if tp else planted_key(rng,max(book)+1))
                        out = test(s,idx,[a,b])
                        assert not out['cap'] and all(z['hits'] for z in out['local'])
                        assert out['score']==64*tp
                        truth.append(out['path_pairs'][0])
                        todo.append(' '.join([*map(str,(stop,gap,bits,f,l,tp)),
                            *[''.join(chr(33+x) for x in w) for w in (a,b)]]))
    r = [subprocess.check_output([exe,m,'1'],cwd=TMP,text=True,
                       input='\n'.join(todo)+'\n') for m in '01']
    assert r[0]==r[1] and [int(row.split()[1]) for row in r[0].splitlines()]==truth
    return dict(pairs=len(truth)//2,conflicts=len(truth)//2)


def main():
    exe = build('cursor')
    start = time.perf_counter()
    tables = bank()
    menu = list(cells())
    ctrl = controls(exe,tables,menu)
    print(ctrl,flush=True)
    t = time.perf_counter()
    paths = [TMP/f'cursor{m}.txt' for m in '01']
    jobs = []
    for m,path in enumerate(paths):
        with path.open('w') as f:
            jobs.append(subprocess.Popen([exe,str(m),'0'],cwd=TMP,stdout=f))
    completed = {}
    while len(completed)<2:
        for i,p in enumerate(jobs):
            if i not in completed and p.poll() is not None:
                completed[i] = [p.returncode,time.perf_counter()-t]
                print(i,completed[i],flush=True)
        if len(completed)<2:
            time.sleep(1)
    report = dict(controls=ctrl,completion=completed,
                  files={p.name:[p.stat().st_size,sha(p.read_bytes())] for p in paths})
    assert completed[0][0]==completed[1][0]==0
    assert paths[0].read_bytes()==paths[1].read_bytes()
    primary = json.loads((OUT/'full.json').read_text())['eyes']
    rows,_ = panels()
    indices = [Index(book,starts) for lang,book,starts,meta in books()]
    counts = Counter()
    groups = {}
    overlap = set()
    for line in paths[0].read_text().splitlines():
        base,stop,gap,bits,f,l,m,n,o,p,join,visits,j,cap,digest = map(int,line.split())
        group = str(base)+'-'+('EN','FI')[l]+'-'+str(2*f+1)+'-'+('same' if bits in (0,3) else 'mixed')
        g = groups.setdefault(group,Counter())
        for a in (g,counts):
            a['cells'] += 1
            a['caps'] += cap!=0
            a['E1_'+str(m)] += 1
            a['E1_paths'] += n
            a['E1_pass'] += n>0
            a['E4_paths_conditional'] += p
            a['both'] += bool(n and p)
            a['joins'] += j
            a['joined_paths'] += join
            a['visits'] += visits
            a['max_visits'] = max(a['max_visits'],visits)
            a['max_joins'] = max(a['max_joins'],j)
        if n or (not gap and stop in (base,83) and bits in (0,3) and (base==82 or stop==base)):
            s = cell(tables,menu,base,stop,gap,bits,f)
            if not gap and (stop==base or (stop==83 and base==82)) and bits in (0,3):
                name = ('D9' if base==9 else 'D1' if stop==83 else 'D')+'-'+('g' if not bits else 's')+'-'+str(1+2*f)
                k = name+'-'+('EN','FI')[l]
                assert s.q==next(c.q for c in menu if c.name==name)
                pr = primary[k]['local'][0]
                assert (m,n,visits)==(pr['last'],pr['hits'],pr['visits'])
                overlap.add(k)
            if n:
                r = test(s,indices[l],wires(rows,s))
                assert r['cap'] is None and r['path_pairs'][0]==join
                assert [z['hits'] for z in r['local']]==[n,p] and r['visits']<=50000000
                counts['E1_offsets'] += r['local'][0]['starts']
                for t,v in zip(('base','40','64'),r['pairs']):
                    counts['pairs_'+t] += v
    assert counts['cells']==167*83*16 and len(overlap)==24
    print(counts,flush=True)
    save('cursor',dict(**report,counts=counts,groups=groups,overlap=len(overlap),
                       seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
