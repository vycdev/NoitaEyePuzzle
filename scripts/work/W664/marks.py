"""Printed punctuation, streams retain their own order, marks wildcarded."""
from itertools import combinations, product
from math import comb
from time import monotonic
import json
from subprocess import check_output
from weave import TEXT, OUT, panels, rng, tokens, separate, pattern
from routes import bitpath

PRINT=('HAHMO VOI SANOA:', '"THIS SEEMS DANGEROUS"')
FLAGS=list(product(range(2),repeat=2))


def source(mask):
    keep=iter(bitpath(mask,7))
    return tuple(''.join(c for c in track if c.isalpha() or next(keep)) for track in PRINT)


def job(tracks,tag,breaks,w):
    return ' '.join([*(s.replace(' ','_').replace('_','!') for s in tracks),str(tag),str(breaks),*map(str,w)])


def inspect(tracks,tag,breaks,path,w):
    q=list(map(iter,tracks))
    events=[(l,next(q[l])) for l in path]
    assert tuple(''.join(x for l,x in row) for row in separate(events,path))==tracks
    cells=[i for i,(l,c) in enumerate(events) if c.isalpha()]
    if breaks:
        t=tokens(events,tag)
        local=[t[i] for i in cells]
    else:
        local=tokens([events[i] for i in cells],tag)
    valid=pattern(local)==pattern(w[i] for i in cells)
    printed=[(l if c.isalpha() else None,c,flag) for l,c,flag in tokens(events,tag)]
    return valid,pattern(printed)==pattern(w)


def batch(jobs):
    cmd='\n'.join(job(*row) for row in jobs)+'\n'
    lines=check_output(['generated/work_W664/marks'],input=cmd,text=True).splitlines()
    assert len(lines)==len(jobs)
    for (tracks,tag,breaks,w),line in zip(jobs,lines):
        hits={}
        for mask in map(int,line.split()):
            path=bitpath(mask,len(w))
            ok,printed=inspect(tracks,tag,breaks,path,w)
            assert ok
            hits[''.join(map(str,path))]=printed
        yield hits


def controls():
    jobs=[]
    truth=[]
    for i in range(48):
        r=rng('short9',i)
        tracks=tuple(''.join(r.choices('AB!C',k=r.randrange(2,6))) for _ in range(2))
        tag,br=FLAGS[i%4]
        n=sum(map(len,tracks))
        w=tuple(r.choices(range(5),k=n))
        expected={}
        for idx in combinations(range(n),len(tracks[0])):
            path=tuple(int(j not in idx) for j in range(n))
            ok,printed=inspect(tracks,tag,br,path,w)
            if ok:
                expected[''.join(map(str,path))]=printed
        jobs.append((tracks,tag,br,w))
        truth.append(expected)
    assert list(batch(jobs))==truth
    big=[]
    paths=[]
    for i in range(24):
        r=rng('plant9',i)
        tracks=source(127 if i<8 else r.randrange(1,127))
        tag,br=FLAGS[i%4]
        path=[i for i,s in enumerate(tracks) for _ in s]
        while True:
            r.shuffle(path)
            q=list(map(iter,tracks))
            events=[(l,next(q[l])) for l in path]
            cells=[j for j,(l,c) in enumerate(events) if c.isalpha()]
            t=tokens(events,tag) if br else tokens([events[j] for j in cells],tag)
            z=[t[j] for j in cells] if br else t
            tracks_of_cells=[path[j] for j in cells]
            a,b=separate(z,tracks_of_cells)
            if tag or set(a)&set(b):
                break
        w=list(range(40,40+len(path)))
        for j,c in zip(cells,pattern(z)):
            w[j]=c
        bad=w[:]
        if tag:
            x,y=a[0],b[0]
            for j,c in zip(cells,z):
                if c==y:
                    bad[j]=w[cells[z.index(x)]]
        else:
            x=next(c for c in a if c in b)
            for j,c in zip(cells,z):
                if path[j]==1 and c==x:
                    bad[j]=82
        for seq,valid in [(w,True),(bad,False)]:
            big.append((tracks,tag,br,seq))
            paths.append((''.join(map(str,path)),valid))
    for (path,valid),d in zip(paths,batch(big)):
        assert (path in d)==valid
    return len(jobs),len(big)


def main():
    start=monotonic()
    p=panels()
    out=dict(controls=controls(),masks=[])
    total=0
    print(out['controls'],flush=True)
    for mask in range(128):
        tracks=source(mask)
        assert tuple(''.join(c for c in t if c.isalpha()) for t in tracks)==TEXT
        k=sum(map(len,tracks))
        windows=[(n,s,v[s:s+k]) for n,v in p.items() for s in range(1,len(v)-k+1)]
        trials=comb(k,len(tracks[0]))*len(windows)
        total+=trials
        hits=[]
        for tag,br in FLAGS:
            jobs=[(tracks,tag,br,w) for n,s,w in windows]
            for (n,s,w),d in zip(windows,batch(jobs)):
                if d:
                    hits.append((tag,br,n,s,d))
        out['masks'].append(dict(mask=mask,trials_per_arm=trials,hits=hits))
        if mask%16==15 or hits or mask==0:
            print(mask,trials,len(hits),monotonic()-start,flush=True)
    out.update(placements_per_arm=total,seconds=monotonic()-start)
    print(total,out['seconds'])
    (OUT/'marks.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
