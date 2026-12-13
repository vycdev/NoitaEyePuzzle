"""One authorized call. 'read' displays only the sealed result."""
import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT/'results/work/W623'
OUT = ROOT/'results/work/W633'
TEMP = ROOT/'generated/work_W633'
sys.path.insert(0,str(ROOT/'scripts/work/W623'))
import gate
from gate import read, write, digest, dumps, pin
import corpus

NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
DATA = ROOT/'data/derived'
FREEZE = 'b551637e74c802d743e5ea4b353f176aaf746ad616e28c52f9c488886f8c1899'


def now():
    return subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip()


def preflight():
    assert sys.flags.optimize == 0
    f = OLD/'freeze.json'
    assert pin(f)==read(OLD/'start.json')['freeze'] and pin(f)['sha256']==FREEZE
    pins = read(f)['pins']
    assert all(pin(ROOT/p)==v for p,v in pins['files'].items())
    _, counts, tables = gate.sources()
    assert gate.freeze_data(counts)==pins
    assert gate.running.PAIRS==[(a,b) for a in range(1,9) for b in range(1,9)]
    assert list(gate.running.PALETTES.items())==[('EN',26),('FI',29)]
    for mod in (gate,gate.running,gate.audit,gate.samples):
        assert str(Path(mod.__file__).relative_to(ROOT)) in pins['files']
    print('Verified',len(pins['files']),'files and all settings including counts',pins['counts'])
    return counts,tables


def physical(m):
    # Assign each cell to its triangle by its position, then order the corners.
    lines = m['rendered_stream'].split('5')
    assert lines.pop()=='' and len(lines)%2==0
    groups = {}
    glyphs = []
    for r,line in enumerate(lines):
        for c,ch in enumerate(line):
            assert ch in '01234'
            glyphs.append(dict(row=r,col=c,x2=2*c+r%2,orientation=int(ch)))
            k,j = divmod(c,3)
            down = j+r%2>=2
            corner = (2 if r%2!=down else (2-j if down else j))
            group = groups.setdefault((r//2,k,down),{})
            assert corner not in group
            group[corner] = ([r,c],ch)
    assert glyphs==m['glyphs']
    tri = []
    for (pair,k,down),g in sorted(groups.items()):
        assert sorted(g)==[0,1,2]
        digits = ''.join(g[i][1] for i in range(3))
        tri.append(dict(index=len(tri),row_pair=pair,type='down' if down else 'up',
                        coordinates=[g[i][0] for i in range(3)],
                        digits=list(map(int,digits)),value=int(digits,5)))
    return tri


def framing():
    messages = corpus.load()
    assert set(messages)==set(NAMES) and corpus.NAMES==NAMES
    csv_rows = []
    raw = []
    for name in NAMES:
        m = messages[name]
        tri = physical(m)
        assert tri==corpus.triangles(m['rows'])==m['trigrams']
        assert [x['value'] for x in tri]==m['values']
        raw.append(m['values'])
        for x in tri:
            csv_rows.append([name,str(x['index']),str(x['row_pair']),x['type'],
                             ''.join(map(str,x['digits'])),str(x['value'])])
    with (DATA/'trigrams.csv').open(newline='') as f:
        reader = csv.reader(f)
        assert next(reader)==['message','index','row_pair','type','digits_base5','value']
        assert list(reader)==csv_rows
    chart = sorted({v for b in raw for v in b[1:]})
    assert len(chart)==83
    wire = [[chart.index(v) for v in b[1:]] for b in raw]
    gate.packet_shape(wire)
    return wire,chart,raw


def evidence(wire,chart,raw):
    return dict(freeze=FREEZE,protocol=pin(OLD/'protocol.md'),wire=digest(dumps(wire)),
                chart=chart,removed=[b[0] for b in raw],lengths=list(map(len,wire)),
                inputs={str(p.relative_to(ROOT)):pin(p) for p in
                        [DATA/'messages.json',DATA/'trigrams.csv',ROOT/'scripts/corpus.py']})


def once(counts):
    assert not any((OUT/p).exists() for p in ('start.json','sealed.json','seal.json'))
    wire,chart,raw = framing()
    gate.BULK = TEMP
    write(OUT/'start.json',dict(utc=now(),inputs=evidence(wire,chart,raw),driver=pin(Path(__file__))))
    out = gate.ticket(wire,counts)
    write(OUT/'sealed.json',out)
    write(OUT/'seal.json',dict(utc=now(),start=pin(OUT/'start.json'),selection=pin(OUT/'sealed.json')))
    print('Sealed')


def sealed():
    seal = read(OUT/'seal.json')
    assert seal['start']==pin(OUT/'start.json') and seal['selection']==pin(OUT/'sealed.json')
    return read(OUT/'sealed.json')


if __name__=='__main__':
    counts,tables = preflight()
    mode, = sys.argv[1:]
    if mode=='frame':
        print(evidence(*framing()))
    elif mode=='once':
        once(counts)
    elif mode=='read':
        out = sealed()
        print({k:v for k,v in out.items() if k!='offer'})
        o = out['offer']
        if o:
            print(o['key'],o['language'],o['scores'])
            for name,b in zip(NAMES,o['text']):
                print(name,''.join(gate.running.ABC[x] for x in b))
        else:
            print('Cap' if out.get('cap') else 'Abstention')
    else:
        assert mode=='preflight'
