"""Generate requested W482 packets. Validate every W496 menu byte physically."""
from pathlib import Path
import sys, subprocess, hashlib
import numpy as np
from time import perf_counter
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W496'))
import replay
from study import generate,t,coord
OUT=ROOT/'results/work/W514'
TMP=ROOT/'generated/work_W514'
replay.BIN=TMP/'replay'
w=t.w
lengths,trie,depths,_=w.load_inputs()

def get(p):
    z=np.load(TMP/f'{p}.npz')
    return z['source'],z['rows']

def draw(p,rune,text):
    packet,key=generate(p-48200,rune,text,lengths,trie,depths)
    b=packet['menu'][key['index']]
    data=bytes(list(b)+list(packet['reset'])+t.flatten(packet['wires'])+t.flatten(packet['depths']))
    raw=subprocess.check_output([TMP/'physical'],input=data)
    paths=subprocess.check_output([TMP/'replay','check'],input=' '.join(map(str,data)).encode())
    assert raw==paths
    stages,source,rows,full,ids=replay.evaluate(packet,key,with_ids=True)
    assert raw[0]==3 and t.canonical(source)==bytes(packet['classes'])
    # Reconstruct the full-match flag by naming each site at first use.
    def canonical(row):
        return t.canonical(row)
    src=bytes(packet['classes'])
    assert [canonical(row)==src for row in rows]==full.tolist()
    assert len(rows)==stages['pair_legal'] and full.sum()==stages['legal']
    np.savez(TMP/f'{p}.npz',source=source,rows=rows[~full],ids=np.array(ids)[~full])
    return dict(p=p,rune=rune,stages=stages,D=int((~full).sum()),attempts=key['attempts'],
                digest=hashlib.sha256(data+source.tobytes()+raw).hexdigest())

def run(split):
    start=perf_counter()
    if split=='test':
        assert (OUT/'freeze.json').exists()
    runes=w.book_runes('XXIV' if split=='train' else 'XLVIII')
    records=[]
    for i,(rune,text) in enumerate(runes):
        if split=='test' and i<24:continue
        for j in range(10):
            records.append(draw(511000+i*10+j,rune,text))
        print(rune,len(records),round(perf_counter()-start,2),flush=True)
    assert len(records)==240
    t.save(OUT/f'{split}_menus.json',dict(records=records,seconds=perf_counter()-start,
        registration=t.digest(w.REGISTRATION),book=t.digest(w.BOOK)))

if __name__=='__main__':
    assert sys.argv[1] in ('train','test')
    run(sys.argv[1])
