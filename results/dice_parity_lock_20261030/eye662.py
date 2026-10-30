"""One raw Eye read, with pre-existing reference seal and exclusive start guard."""
from common662 import *
from graph662 import measure
from certify662 import certify
from collections import Counter

def run():
    clock('stage3_before')
    sealdata=json.loads((P/'REFERENCE_SEAL.json').read_text())
    for path,want in sealdata['files'].items():assert sha(ROOT/path)==want,path
    assert json.loads((P/'CONTROLS.json').read_text())['status']=='PASS'
    # Exclusive persisted guard precedes opening the target, even if the process fails.
    with (P/'EYE_STARTED.json').open('x') as f:f.write(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_path='data/derived/messages.json',maximum_raw_reads=1,prior='Known whole transition graph has triangles; no <=11-deletion test used in design; known published nine-body openings and card constants. A definition lookup in old notes/REPEAT_MAP_20261029.md after model/statistic freeze returned historical position-equality-map summaries, including363 constrained positions/111 classes; no U or OCT and no parameter changes.'))+'\n')
    with (ROOT/'data/derived/messages.json').open() as f:raw=json.load(f)
    names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    S=[raw['messages'][name]['values'][1:] for name in names];del raw
    assert list(map(len,S))==[98,102,117,101,136,123,118,119,113]
    r=measure(S,1200);certify(S,r)
    r['label']='LOCK_ABSENT' if r['lower']>=12 else 'LOCK_PRESENT' if r['upper']<=11 else 'LOCK_UNRESOLVED'
    counts=Counter(sum(S,[]));r['deleted_counts']={v:counts[v] for v in r['deleted']};r['colouring_sizes']=dict(Counter(r['colouring'].values()))
    table=json.loads((P/'REFERENCE_TABLE.json').read_text());placements={}
    for name,t in table.items():
        if name.endswith('/pooled/pooled'):
            placements[name.split('/')[0]]=dict(U_reference=t['U'],OCT_lower_reference=t['lower'],OCT_upper_reference=t['upper'],U_above_all=r['U']>t['maxU'],OCT_certifiably_above_all=r['lower']>t['maxOCTupper'])
    r.update(raw_reads=1,raw_hashes=0,fit=False,body_names=names,placements=placements,reference_seal_sha256=sha(P/'REFERENCE_SEAL.json'))
    save(P/'EYE_RECEIPT.json',r);clock('stage3_checkpoint');print(json.dumps({k:r[k] for k in ('U','lower','upper','packing_lower','label')},sort_keys=True))
if __name__=='__main__':run()
