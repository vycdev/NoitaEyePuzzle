"""One write-once run. Use 'review' to check the archive without another call."""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT/'results/work/W497'
OUT = ROOT/'results/work/W511'
WORK = ROOT/'generated/work_W511'
SRC = ROOT/'scripts/work/W497'
CSV = ROOT/'data/derived/trigrams.csv'
JSON = ROOT/'data/derived/messages.json'
NOTE = ROOT/'notes/work/WORK_W511.md'
sys.path[:0] = [str(HERE),str(SRC)]
import check


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pin(path):
    b = path.read_bytes()
    return dict(sha256=sha(b),size=len(b))


def read(path):
    return json.loads(path.read_bytes())


def prior():
    freeze = read(OLD/'freeze.json')
    assert pin(OLD/'freeze.json')['sha256']=='1e5302bf8440cad8d9da549d98483dd58b06f82ed3ce9652cd88db41de08cd76'
    p = freeze['pins']
    assert len(p['files'])==16
    for name,d in p['files'].items():
        assert pin(ROOT/name)==d,name
    assert (OLD/'protocol.md').read_text().split('## Test as fixed before running')[1].strip()==(
        ROOT/'notes/work/WORK_W497.md').read_text().split('## Test as fixed before running')[1].split('## What was run')[0].strip()
    import gate, model, running
    books,counts,tables = gate.sources()
    assert gate.freeze_data(counts)==p
    assert p['counts']=='5607b80f04ea8f10bad6bd12779eb1cd879be5877ea70387c65d0a3aa85b3ade'
    assert p['lengths']==check.LENGTHS and p['key_count']==194996 and p['limit']==180
    assert len(set(p['alphabet']))==len(p['alphabet'])==82
    assert p['alphabet'][:29]=='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
    assert model.PALETTES=={'EN':26,'FI':29} and model.TRAIN==range(1,17)
    assert model.HEAD==66 and model.PREFIX==24 and model.MIN_CORRECT==1007
    for mod in (gate,running,model,gate.samples,gate.audit,sys.modules['selector']):
        assert str(Path(mod.__file__).resolve().relative_to(ROOT)) in p['files']
    start,commit,seal,reading,grade,outputs = [
        read(OLD/(n+'.json')) for n in ('start','commitment','seal','reading','grade','sealed')]
    assert start['freeze']==pin(OLD/'freeze.json')
    assert reading['seal']==pin(OLD/'seal.json')
    assert seal['outputs']==pin(OLD/'sealed.json') and seal['commitment']==pin(OLD/'commitment.json')
    assert seal['outputs']['sha256']=='84f6fe3ca0e19f679250470f9b48d12a8b85a29f7eb87114e50fc6a4e4d236c0'
    assert freeze['utc']<start['utc']<=commit['utc']<seal['utc']<reading['utc']
    ids = [(t['case'],t['twin']) for t in grade['tickets']]
    wires = []
    nulls = []
    for i,(o,(_,j)) in enumerate(zip(outputs,ids),1):
        wire = check.emit(o['offer']['text'],o['offer']['key'])
        check.verify(wire,o,counts)
        wires.append(wire)
        if j:
            nulls.append(dict(ticket=i,minimum=o['minimum'],best=o['best']))
    assert len(set(sha(model.dumps(w)) for w in wires))==12
    assert sha(model.dumps(wires))==commit['wires']
    cases = []
    for i,a in enumerate(grade['plants']):
        lang = a['language']
        assert lang==('EN' if i<2 else 'FI')
        plain = [list(books[lang][n][s:e]) for n,s,e in a['windows']]
        wire = check.emit(plain,a['key'])
        assert wire==wires[ids.index((i,0))]
        twins = [dict(wire=wires[ids.index((i,j))]) for j in (1,2)]
        cases.append(dict(a,band=model.FRESH[i%2],plain=plain,wire=wire,twins=twins))
    # Original grading function is synthetic-only, never given the Eye wire.
    result = gate.grade(cases,ids,wires,outputs,reading['flags'],books,tables)
    assert result=={k:v for k,v in grade.items() if k not in ('plants','twin_attempts')}
    assert result['passed'] and result['credit']==4 and result['exact']==2
    assert len(nulls)==8 and result['readable_twins']==0
    assert all(t['readable']==(t['twin']==0) for t in result['tickets'])
    for t in result['tickets']:
        if not t['twin']:
            assert t['errors']==([] if t['language']=='EN' else [[i,0] for i in range(9)])
    return counts,dict(pins=16,counts=p['counts'],freeze=start['freeze'],grade=pin(OLD/'grade.json'),
                       sealed=seal['outputs'],wires=commit['wires'],nulls=nulls,
                       training={k:sum(r[-1] for r in v) for k,v in counts.items()})


def carriers():
    from work.W311.physical_audit import reconstruct
    from work.W292 import framing
    import model
    c,j = CSV.read_bytes(),JSON.read_bytes()
    packet = reconstruct(c,j,83)
    data = json.loads(j)['messages']
    for name in framing.NAMES:
        a = data[name]
        assert a['glyphs']==[dict(row=i,col=k,x2=2*k+i%2,orientation=x)
                             for i,row in enumerate(a['rows']) for k,x in enumerate(row)]
    w = packet.bodies
    check.contract(w)
    model.packet_shape(w)
    report = packet.describe(model.BODY_NAMES,66)
    report['support'] = len(set(sum(w,[])))
    report['doubles'] = sum(a==b for row in w for a,b in zip(row,row[1:]))
    return w,report


def reject(fn,*args):
    try:
        fn(*args)
    except (ValueError,AssertionError):
        return
    raise RuntimeError('corruption accepted')


def corruptions(w):
    from work.W311.physical_audit import reconstruct
    import model
    c,j = CSV.read_bytes(),JSON.read_bytes()
    rows = list(csv.reader(io.StringIO(c.decode())))
    rows[1][-1] = str((int(rows[1][-1])+1)%83)
    buf = io.StringIO()
    csv.writer(buf).writerows(rows)
    reject(reconstruct,buf.getvalue().encode(),j,83)
    obj = json.loads(j)
    row = obj['messages']['east1']['rows'][0]
    row[0] = (row[0]+1)%5
    reject(reconstruct,c,json.dumps(obj).encode(),83)
    for problem in ['head','double','length','support']:
        bad = [b[:] for b in w]
        if problem=='head':
            bad[0][0] = (bad[0][1]+1)%65
        elif problem=='double':
            bad[0][2] = bad[0][1]
        elif problem=='length':
            bad[-1].pop()
        else:
            for b in bad:
                for i,x in enumerate(b):
                    if x==0:
                        b[i] = next(k for k in (1,2,3) if k not in b[i-1:i+2])
            assert len(set(sum(bad,[])))==82 and all(a!=c for b in bad for a,c in zip(b,b[1:]))
        reject(check.contract,bad)
        reject(model.packet_shape,bad)
    return ['csv','orientation','head','double','length','support']


def prepare():
    counts,grade = prior()
    import model
    w,report = carriers()
    rejected = corruptions(w)
    data = model.dumps(dict(wire=w,counts=counts))
    paths = [CSV,JSON,HERE/'ticket.py',HERE/'check.py',ROOT/'scripts/corpus.py',
             ROOT/'scripts/work/W292/framing.py',ROOT/'scripts/work/W311/physical_audit.py']
    fixed = NOTE.read_bytes().split(b'## Test as fixed before running')[1].split(b'## What was run')[0].strip()
    receipt = dict(prior=grade,carriers=report,rejected=rejected,wire=sha(model.dumps(w)),
                   stdin=sha(data),fixed=sha(fixed),files={str(x.relative_to(ROOT)):pin(x) for x in paths})
    return receipt,data


def main():
    if not __debug__ or sys.argv[1:] not in (['preflight'],['spend'],['review']):
        raise SystemExit('Use -I -B and preflight, spend or review')
    if sys.argv[1]=='spend' and (OUT/'attempt.json').exists():
        raise SystemExit('Already spent')
    t = time.monotonic()
    receipt,data = prepare()
    import model
    if sys.argv[1]=='preflight':
        print(receipt,time.monotonic()-t)
        return
    attempt = OUT/'attempt.json'
    result = OUT/'output.json'
    seal = OUT/'seal.json'
    if sys.argv[1]=='spend':
        assert not result.exists() and not seal.exists()
        model.write(attempt,dict(utc=model.utc(),checks=receipt,elapsed=time.monotonic()-t))
        start = time.monotonic()
        raw = subprocess.check_output([sys.executable,'-I','-B',str(SRC/'running.py')],
                                      input=data,cwd=WORK)
        elapsed = time.monotonic()-start
        with result.open('xb') as f:
            f.write(raw)
        model.write(seal,dict(utc=model.utc(),attempt=pin(attempt),output=pin(result),wall=elapsed))
        print(read(seal))
        return
    assert receipt==read(attempt)['checks']
    assert read(seal)['attempt']==pin(attempt) and read(seal)['output']==pin(result)
    out = read(result)
    print({k:v for k,v in out.items() if k not in ('offer','histogram')})
    if out['offer']:
        abc = read(OLD/'freeze.json')['pins']['alphabet']
        for name,row in zip(model.BODY_NAMES,out['offer']['text']):
            print(name,''.join(abc[x] for x in row))


if __name__=='__main__':
    main()
