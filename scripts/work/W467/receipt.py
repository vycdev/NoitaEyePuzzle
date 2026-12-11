"""Regenerate all synthetic inputs separately and inventory exact W467 artifacts."""
from score import G,R,sha
import sys,time,json
from pathlib import Path
import draw,density,cross,natural,damaged,dense_natural

INPUTS=('flat key natural placements damaged damaged_key dense dense_key '
        'dense_natural dense_natural_key cross cross_key').split()
OUTPUTS=('fits second natural_fits damaged_fit damaged_check dense_fit dense_check '
         'dense_natural_fits cross_fit cross_check').split()

def rebuild():
    start=time.monotonic()
    work=G/'repeat'
    work.mkdir(exist_ok=True)
    compact=work/'compact'
    compact.mkdir(exist_ok=True)
    (compact/'rates.json').write_bytes((R/'rates.json').read_bytes())
    for module in (draw,density,cross,natural,damaged,dense_natural):
        module.G=work
        module.R=compact
    draw.main()
    natural.generate()
    damaged.cases()
    density.generate()
    dense_natural.generate_controls()
    cross.generate_cross()
    for name in INPUTS:
        path=name+'.json'
        assert (work/path).read_bytes()==(G/path).read_bytes(),path
    draw.dump(R/'rebuild.json',dict(identical=INPUTS,seconds=time.monotonic()-start))

def manifest():
    base=Path('scripts/work/W467')
    files=[G/(name+'.json') for name in INPUTS+OUTPUTS]
    files+=sorted(p for p in base.iterdir() if p.suffix in ('.py','.cpp'))
    pins={str(p):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in files}
    draw.dump(R/'manifest.json',pins)
    sizes=[]
    for p in R.iterdir():
        assert p.is_file() and p.suffix=='.json'
        json.loads(p.read_bytes())
        sizes.append(p.stat().st_size)
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print(len(sizes),max(sizes),sum(sizes))

if __name__=='__main__':
    if sys.argv[1]=='rebuild':rebuild()
    else:manifest()
