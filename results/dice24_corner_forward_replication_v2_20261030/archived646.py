import json,pathlib,hashlib
from physical646 import verify_original,verify_null
from lag646 import lag
P=pathlib.Path(__file__).resolve().parent
source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated/main.jsonl')
a=json.loads((P/'AUTHENTICATION.json').read_text())['archive']; assert hashlib.sha256(source.read_bytes()).hexdigest()==a['sha256']
packets=[q for line in source.open() if (q:=json.loads(line))['trial'] in (616100015,616100009) and q['id'] in ('DICE24','DICE24_NULL')]
assert len(packets)==4
old={(q['trial'],q['id']):q for q in json.loads((P.parent/'dice24_five_six_floor_fresh_20261030/ROWS.json').read_text())}
for trial,expected in ((616100015,11),(616100009,9)):
    o=next(q for q in packets if q['trial']==trial and q['id']=='DICE24'); n=next(q for q in packets if q['trial']==trial and q['id']=='DICE24_NULL')
    assert verify_original(o)==1027; verify_null(o,n)
    for q in (o,n):
        v=lag(q['S']); h=old[trial,q['id']]
        assert all(v[k]==h[k] for k in ('S2','E8','counts','opportunities','occupancy'))
    assert lag(o['S'])['S2']==45 and lag(o['S'])['counts'][:2]==[0,expected]
(P/'ARCHIVED_PARTIAL.json').write_text(json.dumps({'status':'PARTIAL','originals_physically_reconstructed':2,'nulls_verified':2,'lag_rows_match':4,'archived_full_file_sha256':a['sha256'],'remaining':'independent graph, passage rediscovery, actual production runner and fault injection'},indent=2)+'\n')
print('two original physical replays and two null checks passed; four lag rows matched')
