"""Run from repo root. Freeze -> fresh -> inspect -> record -> reveal -> verify."""
import copy
import json
import secrets
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from draws import *
import certificate, restrictions

HERE = Path(__file__).resolve().parent
NOTE = ROOT/'notes/work/WORK_W623.md'
PINS = [HERE/name for name in ['running.py','draws.py','replay623.py','gate.py','certificate.py','restrictions.py']]
PINS += [ROOT/'scripts'/name for name in [
    'work/W372/model.py','work/W372/selector.py','work/W372/samples.py',
    'work/W060/solver.py','work/W004/trial.py','work/W214/source.py','work/W214/core.py',
    'lag4_isomorph_precision.py','class_xgak.py']]
PINS += list(samples.SOURCES.values())+[OUT/'protocol.md']


def freeze_data(counts):
    return dict(python=sys.version,files={str(p.relative_to(ROOT)):pin(p) for p in PINS},
                counts=digest(dumps(counts)),alphabet=running.ABC,limit=running.LIMIT,
                lengths=list(LENGTHS),key_count=1856,minimum_correct=1007)


def ticket(wire,counts):
    data = dumps(dict(wire=wire,counts=counts))
    raw = subprocess.check_output([sys.executable,'-I','-B',str(HERE/'running.py')],
                                  input=data,cwd=BULK)
    return json.loads(raw)


def checked(value,expected):
    assert digest(dumps(value))==expected


def grade(cases,ids,wires,outputs,flags,books,replay):
    assert len(cases)==4 and len(ids)==len(wires)==len(outputs)==len(flags)==12
    assert sorted(map(tuple,ids))==[(i,j) for i in range(4) for j in range(3)]
    distances = [verify_case(c,books) for c in cases]
    exact,credit,false_calls = 0,0,0
    results = []
    for (i,j),wire,out,flag in zip(ids,wires,outputs,flags):
        case = cases[i]
        assert wire==(case['wire'] if not j else case['twins'][j-1]['wire'])
        assert not out.get('cap') and out['cpu']<=running.LIMIT and type(flag) is bool
        size = audit.verify(wire,out,replay)
        o = out['offer']
        assert o or not flag
        info = dict(case=i,twin=j,language=case['language'],readable=flag,minimum=out['minimum'],
                    scored=size,cpu=out['cpu'],key=o and o['key'],model=o and o['language'])
        if o:
            assert emit(o['text'],o['key'])==wire==audit.forward(o['text'],o['key'])
            info['replayed_bodies'] = len(wire)
            if not j:
                errors = [[a,b] for a,row in enumerate(case['plain'])
                          for b,x in enumerate(row) if x!=o['text'][a][b]]
                info.update(correct=1027-len(errors),errors=errors)
                exact += not errors
                credit += len(errors)<=20
        if j:
            false_calls += flag
        results.append(info)
    return dict(passed=credit>=3 and false_calls==0,credit=credit,exact=exact,
                readable_twins=false_calls,distances=distances,tickets=results)


def rehearse(books,counts,replay):
    salt = 'development'
    cases = generate(books,salt,False)
    ids,wires = deck(cases,salt)
    flags = [j==0 for i,j in ids]
    previous = read(OUT/'development.json')['cases']
    outputs = [previous[i]['results'][j] for i,j in ids]
    assert ticket(wires[0],counts)['winners']==outputs[0]['winners']
    invalid = copy.deepcopy(outputs)
    next(o for o in invalid if o['offer'])['offer']['key'][1] ^= 1
    capped = [dict(cap=True)]+outputs[1:]
    rejected = []
    for name,bad in [('digest',invalid),('missing',outputs[:-1]),('key',invalid),('cap',capped)]:
        try:
            if name=='digest':
                checked(bad,digest(dumps(outputs)))
            else:
                grade(cases,ids,wires,bad,flags,books,replay)
        except AssertionError:
            rejected.append(name)
        else:
            raise RuntimeError(name)
    flags[next(i for i,o in enumerate(outputs) if not flags[i] and o['offer'])] = True
    bad = grade(cases,ids,wires,outputs,flags,books,replay)
    assert bad['readable_twins']==1 and not bad['passed']
    write(OUT/'rehearsal.json',dict(rejected=rejected,readable_control_failed=True,
                                  cpu=[o['cpu'] for o in outputs]))


def main():
    mode = sys.argv[1]
    books,counts,replay = sources()
    if mode=='rehearse':
        return rehearse(books,counts,replay)
    if mode=='freeze':
        with (OUT/'protocol.md').open('xb') as f:
            f.write(NOTE.read_bytes())
        return write(OUT/'freeze.json',dict(utc=utc(),pins=freeze_data(counts)))
    frozen = read(OUT/'freeze.json')
    assert frozen['pins']==freeze_data(counts)
    if mode=='fresh':
        write(OUT/'start.json',dict(utc=utc(),freeze=pin(OUT/'freeze.json')))
        salt = secrets.token_hex(32)
        cases = generate(books,salt,True)
        ids,wires = deck(cases,salt)
        truth = dict(salt=salt,cases=cases,ids=ids)
        write(OUT/'commitment.json',dict(utc=utc(),answers=digest(dumps(truth)),
                                          wires=digest(dumps(wires))))
        outputs = [ticket(w,counts) for w in wires]
        write(OUT/'sealed.json',outputs)
        write(OUT/'seal.json',dict(utc=utc(),outputs=pin(OUT/'sealed.json'),
                                   commitment=pin(OUT/'commitment.json')))
        print('Sealed. Enter twelve Y/N flags in ticket order.',flush=True)
        line = input().strip().upper()
        assert len(line)==12 and set(line)<=set('YN')
        flags = [x=='Y' for x in line]
        write(OUT/'reading.json',dict(utc=utc(),flags=flags,seal=pin(OUT/'seal.json')))
        write(OUT/'reveal.json',dict(utc=utc(),salt=salt))
    else:
        assert mode=='verify'
    assert read(OUT/'start.json')['freeze']==pin(OUT/'freeze.json')
    assert read(OUT/'reading.json')['seal']==pin(OUT/'seal.json')
    seal = read(OUT/'seal.json')
    assert seal['outputs']==pin(OUT/'sealed.json')
    assert seal['commitment']==pin(OUT/'commitment.json')
    commitment = read(OUT/'commitment.json')
    seed = read(OUT/'reveal.json')['salt']
    recreated = generate(books,seed,True)
    ids,wires = deck(recreated,seed)
    checked(dict(salt=seed,cases=recreated,ids=ids),commitment['answers'])
    checked(wires,commitment['wires'])
    receipt = grade(recreated,ids,wires,read(OUT/'sealed.json'),read(OUT/'reading.json')['flags'],
                    books,replay)
    receipt['certificates'] = certificate.certify(
        wires,read(OUT/'sealed.json'),[None if j else recreated[i] for i,j in ids],books)
    for c in receipt['certificates']:
        assert c['exact_agreement']
    receipt['source_heads'] = restrictions.check(recreated,books,True)
    receipt['aliases'] = [
        [p for p in running.PAIRS if emit(c['plain'],(*p,c['key'][2]))==c['wire']]
        for c in recreated]
    receipt['plants'] = [{k:c[k] for k in ('language','key','proposal','windows')}
                         for c in recreated]
    receipt['twin_attempts'] = [[t['proposal'] for t in c['twins']] for c in recreated]
    if mode=='fresh':
        write(OUT/'grade.json',receipt)
    else:
        assert read(OUT/'grade.json')==receipt
    print({k:receipt[k] for k in ("passed","credit","exact","readable_twins")})


if __name__=='__main__':
    if sys.argv[1]=='inspect':
        assert pin(OUT/'sealed.json')==read(OUT/'seal.json')['outputs']
        for i,out in enumerate(read(OUT/'sealed.json'),1):
            o = out['offer']
            print('Ticket',i)
            if o:
                for b in o['text']:
                    print(''.join(running.ABC[x] for x in b))
            else:
                print('No selection')
    else:
        main()
