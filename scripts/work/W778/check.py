"""Small final checks of coverage, artifacts, and the published primary decision."""
from hashlib import sha256
import json
import sys

import numpy as np
import scipy

from common import X, TMP, ROOT, OUT, HIST, SPEC, READ, NEXT, output, score, grid, E, DK, rng
from decision import calibrated, decide


def read(key):
    return json.loads((OUT/(key+'.json')).read_text())


def file_record(p):
    data = p.read_bytes()
    return {'size':len(data),'sha256':sha256(data).hexdigest()}


def validate():
    t = read('target')
    ctl = read('controls')
    assert t['readers']==READ and t['histories']==HIST and len(NEXT)==3478
    eyes = np.array([t['eyes'][n]['counts'] for n in READ])
    original = {}
    assert np.array_equal(score(grid([E]),audit=1,capture=original)[0],eyes)
    assert len({a.tobytes() for a in original.values()})==8
    for name in ['decks','labels']:
        g = rng(name)
        for row in read('joint_'+name)['KR']:
            capture = {}
            pack = X.relabelled(g,E) if name=='labels' else E
            decks = DK if name=='labels' else {k:X.random_deck(g,b) for k,b in DK.items()}
            assert score(grid([pack]),decks,capture=capture)[0].tolist()==row
            for key,mask in capture.items():
                if key=='RF' or key.endswith('U0'):
                    assert np.array_equal(mask,original[key])
    table = calibrated()
    assert len(read('calibration')['bands'])==16
    for key,v in decide(eyes[None],table).items():
        assert t[key]==v[0].tolist()
    # Full range of R, all readers fixed to the same value.
    synthetic = np.zeros((len(NEXT)+1,len(READ),2),int)
    synthetic[:,:,1] = np.arange(len(synthetic))[:,None]
    flags = decide(synthetic,table)
    assert flags['flags'].sum(0).tolist()==[0,2,0,0]
    assert flags['reader_flags'].sum(0).tolist()==[[0,2,0,0]]*len(READ)
    assert (flags['flags'][:2,1]).all()
    for band in read('calibration')['bands'].values():
        assert sum(band['A'])==sum(band['F'])==10000
    for name in ['N3','N773','N1','labels','decks']:
        receipt = read('joint_'+name)
        kr = np.array(receipt['KR'],int)
        check = decide(kr,table)
        assert np.array_equal(check['flags'],receipt['global_flags'])
        assert check['flags'].sum(0).tolist()==t[name]['flags']
        if name in ctl['nulls']:
            assert check['flags'].sum(0).tolist()==ctl['nulls'][name]['flags']
    # Reconstruct the local own-plant checks from the compact planted-rank pairs.
    # Each compatible physical reader saw exactly the same rank inputs.
    local = np.zeros((4,2,13),int)
    saved = read('own')
    for hi,h in enumerate(HIST):
        for li,lang in enumerate(X.LANGS):
            for j,(deck,fr,st) in enumerate(SPEC.values()):
                field = 'RF' if deck is None else 'D9.c'+str(st)
                r = np.array(saved[f'{h}/{lang}/{field}']['joint'])[:,1]
                local[hi,li,j] = int((r<=1).sum()) if h=='Hb2' else 0
    assert np.array_equal(local,ctl['own_local'])
    assert (np.array(ctl['own_global'])<=local).all() and local.max()<=25
    assert ctl['nulls']['N3']['flags']==[0,140,0,0]
    assert read('plant_checks')['physical']==48000 and read('plant_checks')['rejected']==0
    assert len(read('own'))==24 and all(len(v['joint'])==500 for v in read('own').values())
    assert len(read('forks')['cells'])==32
    assert all(len(v)==13 for v in read('forks')['cells'].values())
    assert read('replay')['replayed']==53298
    assert read('verify_envelope')['holm']==read('envelope')['eye']['holm']
    assert read('verify_bits')['n']==269 and read('audit')['orders']==362880
    for name,result in read('verify_ceiling')['results'].items():
        assert result['bound']==read('branches')[name]['bound']
    assert all(a['resolved']==2000 for a in read('bitspace')['rows'].values())
    # Reader failure handling for padded, top-read, and double cases.
    rows = grid([E]*4)
    rows[1,:,1] = DK['D9'][0]
    rows[2,0,6] = E[0][5]
    rows[3,1,2] = E[1][1]
    result = score(rows)
    for j,(dn,f,s) in enumerate(SPEC.values()):
        if dn is None:
            continue
        if dn=='D9' and s==1:
            assert (result[1,j]==-1).all()
        assert (result[2,j]==-1).all()
        assert (result[3,j,0]<0)==(s==1)
    assert ctl['power']==[False]*4 and t['verdict']==['UNCLEAR']*4


if __name__ == '__main__':
    validate()
    if '--compact' in sys.argv:
        for path,record in read('manifest')['inputs'].items():
            assert file_record(ROOT/path)==record
        print('Compact checks passed. All four global power checks fail.')
        raise SystemExit(0)
    bulk = ['nulls.npz','own.npz','exact.npy','joint.npz','bitspace.npz','envelope.npy','reproduce.npz',
            'allocation.npz','proof_N1.json.gz','proof_N3.json.gz']
    bulk += [f'repro_{i}_{j}.npy' for i in range(2) for j in range(2)]
    inputs = [p.resolve() for p in (TMP/n for n in ['messages.json','trigrams.csv','deck.json','kal_en.txt','kal_fi.txt'])]
    inputs += [ROOT / 'scripts/work'/p for p in ['W721/w721lib.py','W765/w765lib.py','W771/w771lib.py',
                                                  'W772/w772lib.py','W772/posthoc.py','W773/w773lib.py']]
    output('manifest',dict(command='sh scripts/work/W778/recreate.sh',python=sys.version,
                           numpy=np.__version__,scipy=scipy.__version__,
                           inputs={str(p.relative_to(ROOT)):file_record(p) for p in inputs},
                           bulk={str((TMP/n).relative_to(ROOT)):file_record(TMP/n) for n in bulk}))
    sizes = [p.stat().st_size for p in OUT.iterdir() if p.is_file()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))
