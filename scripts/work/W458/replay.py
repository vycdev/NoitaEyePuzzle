"""Independent physical-coordinate, published carrier and occurrence replay."""
from collections import defaultdict
from hashlib import sha256, sha1
from pathlib import Path
import json

OUT=Path('results/work/W458')
SRC=Path('generated/work_W458')
PINS={'eyes.json':'5c818057891056724636a5b159cd77061b3df3b6',
      'tri.json':'6f8c54836891c703d7026f0f875d344ac0a14c65',
      'grid-source.txt':'0e92f81628c36a85ba2963cd16a8653f69a1f9eb',
      'tri-source.txt':'73fe1309b9f19bb798e76e015bf8bfe722267e15',
      'seq-source.txt':'5519f7e3e98abae74f6ee05033367390f470c8cc'}


def sources():
    manifest={}
    files=list(PINS)+['seq.json','korean.md','january.md']
    for report in ['east-three-fifth-band-seams','vertical-order-of-the-printed-bands',
                   'copied-paths-and-independent-directions']:
        files.extend([report+'.md',report+'-notes.md'])
    for f in files:
        b=(SRC/f).read_bytes()
        manifest[f]=dict(bytes=len(b),sha256=sha256(b).hexdigest())
        if f in PINS:
            assert sha1(b'blob %d\0'%len(b)+b).hexdigest()==PINS[f]
    w=json.loads(Path('results/work/W423/audit.json').read_text())
    for f in ['seq.json','korean.md']:
        assert manifest[f]==w['inputs']['generated/work_W423/'+f]
    return manifest


def pack(points):
    # x2 consecutive runs. The two outer pupils sit on the same row.
    grouped=defaultdict(list)
    for (r,x),d in points.items():
        assert x%2==r%2 and 0<=d<=4
        grouped[r//2+1].append((x,r,d))
    strips={}
    for b,pts in sorted(grouped.items()):
        pts.sort()
        assert [x for x,r,d in pts]==list(range(len(pts))) and len(pts)%3==0
        strips[b]=[]
        for i in range(0,len(pts),3):
            a,c,z=pts[i:i+3]
            assert a[1]==z[1]!=c[1]
            verts=[a,z,c] if a[1]%2==0 else [z,a,c]
            ds=[d for x,r,d in verts]
            strips[b].append(dict(band=b,slot=i//3,rx2=[[r,x] for x,r,d in verts],
                                  digits=ds,value=int(''.join(map(str,ds)),5)))
    return strips


def shape(w,k=8):
    def canonical(t):
        return [t.index(v) for v in t]
    return [i for i in range(len(w)-k+1)
            if canonical(w[i:i+k])==[0,1,2,3,4,2,6,0,4][:k]]


def edges(seq,screen):
    index=defaultdict(list)
    for n,w in seq.items():
        for j in range(len(w)-1):
            index[tuple(w[j:j+2])].append(f'{n}:{j}')
    rev={tuple(sorted((i,j))) for (x,y),starts in index.items() if x<y
         for i in starts for j in index.get((y,x),[])}
    assert rev=={tuple(sorted([a,b])) for rows in screen['pairs'].values() for a,b,_,_ in rows}
    assert len({(x,y) for x,y in index if x<y and (y,x) in index})==screen['reciprocal_types']
    same=sorted([sorted([a,b]) for a,b in rev if a.split(':')[1]==b.split(':')[1]])
    assert same==sorted([sorted([a,b]) for a,b,_ in screen['same_index']])
    found={}
    for family,prefix in enumerate(['east1 west1 east2','east4 west4 east5'],1):
        names=prefix.split()
        columns=list(zip(*(seq[n] for n in names)))
        assert len(set(columns[0]))==3
        stop=next(i for i,t in enumerate(columns[1:],1) if len(set(t))>1)
        for j in range(1,stop-1):
            for n in names:
                found[f'{n}:{j}']=[family,*seq[n][j:j+2]]
    assert found==screen['registered']
    return [list(p) for p in sorted(rev) if set(p)&found.keys()]


def main():
    report={'source_manifest':sources()}
    first=json.loads((OUT/'screen.json').read_text())
    messages=json.loads(Path('data/derived/messages.json').read_text())['messages']
    eyes,tri,seq=[json.loads((SRC/(f+'.json')).read_text()) for f in ('eyes','tri','seq')]
    measured={}
    strips={}
    for n,m in messages.items():
        key=n[:-1]+'-'+n[-1]
        points={(g['row'],g['x2']):g['orientation'] for g in reversed(m['glyphs'])}
        kpoints={(r,row['x0']//6+2*c):v for r,row in enumerate(eyes[key]) for c,v in enumerate(row['v'])}
        assert points==kpoints and len(points)==len(m['glyphs'])
        assert all(row['x0']%6==0 for row in eyes[key])
        strips[n]=pack(kpoints)
        flat=sum(strips[n].values(),[])
        assert len(flat)==len(tri[key])==len(m['trigrams'])
        for j,(cell,(d,kind)) in enumerate(zip(flat,tri[key])):
            assert kind==('D' if cell['slot']%2==0 else 'U')
            assert cell['digits']==(d if kind=='D' else [d[1],d[0],d[2]])
            assert [[r,x//2] for r,x in cell['rx2']]==m['trigrams'][j]['coordinates']
            cell['raw']=j
        measured[n]=[c['value'] for c in flat]
        assert measured[n]==seq[key]==m['values']
        assert shape(measured[n])==first['shape'][n]
    report['panels']={n:dict(cells=len(w),nine_starts=shape(w,9)) for n,w in measured.items()}
    report['copy_incident']=edges(measured,first['moves'])
    e3=strips['east3']
    b5=e3[5]
    assert len(b5)==26 and b5[-1]['raw']==129 and len(e3[6])==7
    report['seam_cells']={c['raw']:c for c in sum(e3.values(),[]) if c['raw'] in
        [*range(101,109),127,128,129,130,131,132,52,53,54,26,27,28]}
    for pos,row in zip([4,2,1],first['routes']):
        bands=[1,2,3,4,6]
        bands.insert(pos,5)
        cells=sum([e3[i] for i in bands],[])
        w=[c['value'] for c in cells]
        i=cells.index(b5[-1])
        assert i==row['anchor_position'] and [c['raw'] for c in cells[i-2:i+4]]==row['exit_raw']
        assert w[i-2:i+4]==row['exit_values'] and w[i-28:i-20]==row['entry_values']
        assert shape(w)==row['exact_shape'] and sha256(bytes(w)).hexdigest()==row['whole_sequence_sha256']
        assert sum(a!=b for a,b in zip(w,seq['east-3']))==row['mismatches']
    print(report['panels'],report['seam_cells'][129],report['copy_incident'])
    (OUT/'replay.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    main()
