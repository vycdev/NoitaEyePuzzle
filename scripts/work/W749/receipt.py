"""Verify final coverage and record hashes for regenerable data in generated/work_W749."""
import hashlib
import json
from common import OUT,TMP,save


def read(stem):
    return json.loads((OUT/(stem+'.json')).read_text())


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for buf in iter(lambda:f.read(1024**2),b''):
            h.update(buf)
    return dict(bytes=path.stat().st_size,sha256=h.hexdigest())


def check():
    bulk={name:digest(TMP/name) for name in ('checks.txt','packet.txt','boundary_checks.txt',
           'long_controls.txt','rotchecks.txt','new.bin','edit_checks.txt','edited.bin')}
    for name,tag in [('new.bin','rotations'),('edited.bin','edit_registry')]:
        assert all(read(tag)[k]==v for k,v in bulk[name].items())
    literal=read('literal')
    assert not literal['complete']
    assert len(literal['rows'])==32
    assert sum(sum(x['counts'].values()) for x in literal['rows'].values())==338688
    primary=read('capacity')
    assert len(primary['cells'])==80
    for j in range(3):
        assert sum(rows[j][0] for rows in primary['cells'].values())==1457262016
        assert all(rows[j][1]==0 for rows in primary['cells'].values())
    boundaries=read('boundaries')['totals']
    assert len(boundaries)==11 and all(g['counts'][-1]==0 for g in boundaries.values())
    assert sum(g['nominal'] for g in boundaries.values())==802637664801472
    assert max(sum(g['cpu'][side] for g in boundaries.values()) for side in range(2))<1500
    long=read('long')
    assert long['rows']==[720,720] and len(long['panels'])==9
    assert all(len(p)==5 and min(c['min'] for c in p.values())>36 for p in long['panels'].values())
    assert read('rotated')['totals'][-1]==0
    edits=read('exception')
    assert edits['registry_totals'][-1]==0
    assert len(edits['groups'])==4 and all(g['totals'][-1]==0 for g in edits['groups'].values())
    physical=read('physical')
    assert physical['rows']==80 and physical['exit_code']==0
    assert physical['cpu']+primary['cpu']['events']<1500
    save('bulk',bulk)
    stems=('aliases boundaries boundary_checks bulk capacity controls edit_checks edit_registry '
           'exception literal long long_checks physical rot_checks rotated rotations').split()
    stems+=['long_'+p for p in long['panels']]
    sizes=[(OUT/(stem+'.json')).stat().st_size for stem in stems]
    print('result files, total bytes, max bytes',len(sizes),sum(sizes),max(sizes))
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2


if __name__=='__main__':check()
