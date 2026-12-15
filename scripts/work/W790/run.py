"""One ordered W790 decision run. Only aggregates and public input commitments persist."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
from inputs import (GEN, OUT, HERE, IDS, L, cell, packets, prepare, traces, replay, save,
                    split, digest)
from controls import fmt, invoke

ROUTES=('rows','segments')


def check_controls():
    tiny=json.loads((OUT/'tiny.json').read_text())
    assert tiny['total']==5162 and set(tiny['checks'])==set(ROUTES+('dfs','layer'))
    for route in ROUTES:
        tested=json.loads((OUT/f'controls_{route}.json').read_text())
        assert len(tested)==144
        for r in tested:
            if r['tag'].endswith('_open'):
                assert r['status'] in ('YES','CAP') and r['limit']==1
            else:
                bad=r['tag'].startswith('j') and r['tag'].endswith('_2')
                assert r['status']==('NO' if bad else 'YES')


def stamp():
    return subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip()


def batch(name,w,decks):
    todo=[]
    for cid in IDS:
        c=cell(cid,decks)
        ys,event=traces(c,w)
        info=dict(id=cid,events=event)
        if ys is None:
            todo.append((info,c,None))
            continue
        if name=='eyes':
            assert [v for v in event if v[1]>1]==split[cid]['split_events']
        data=fmt(name+'_'+str(cid),c,ys)
        prefixes={tuple(y[:t]) for y in ys for t in range(len(y))}
        info.update(n=sum(map(len,ys)),layers=len(prefixes),
                    sha=digest(data.partition(' ')[2].encode()))
        todo.append((info,c,data))
    return todo


def run(route,name,w,todo):
    budget=1800 if name=='eyes' else 30
    total=0.
    records=[]
    for i,(info,c,data) in enumerate(todo):
        limit=(budget-total)/(len(todo)-i)
        assert limit>0
        if data is None:
            rec=dict(status='FORBIDDEN',sec=0,limit=limit)
        else:
            rec,wit=invoke(route,[(data,limit,-1)])[0]
            if wit:
                replay(c,w,wit[0],wit[1:])
                rec['regenerated']=True
            if not info['events'][-1][-1]:
                assert rec['status']=='NO'
        total+=rec['sec']
        records.append(dict(**info,**rec))
        if name=='eyes':
            print(stamp(),name,route,c.cid,rec['status'],rec['sec'],rec.get('nodes',0),flush=True)
        save(name+'_'+route,records)
    assert total<=budget
    return records


def main():
    check_controls()
    prepare(real=True)
    save('run_sources',{f.name:digest(f.read_bytes()) for f in HERE.iterdir() if f.is_file()})
    with ThreadPoolExecutor(max_workers=2) as pool:
        for name,w,decks in packets():
            todo=batch(name,w,decks)
            jobs=[pool.submit(run,route,name,w,todo) for route in ROUTES]
            a,b=[j.result() for j in jobs]
            for r,s in zip(a,b):
                assert r['status']==s['status'] or 'CAP' in (r['status'],s['status'])
            print(stamp(),name,*[(' '.join(r['status'][0] for r in data),
                                  round(sum(r['sec'] for r in data),3)) for data in (a,b)],flush=True)


if __name__=='__main__':
    main()
