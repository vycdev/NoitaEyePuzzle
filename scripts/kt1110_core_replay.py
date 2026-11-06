"""Replay inherited named cores, without loading an Eye packet."""
from kt1110_independent import *
import csv

def main():
    clock('stage1_core_supplement_before')
    path=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/df1107/Eye.csv')
    assert path.exists(),'1107 core table must be available in the authorized read-only clone'
    unique={}
    with path.open() as f:
        for raw in csv.DictReader(f):
            if raw['arm']!='U' or raw['tier']!='1':continue
            key=tuple(int(raw[k]) for k in ['g','b1','t1','b2','t2'])
            if key not in unique:unique[key]={k:(v if k=='arm' else int(v)) for k,v in raw.items()}
    atlas=read(ROOT/'results/deckfamily_1107_20261106/CORE_ATLAS1107.json');assert len(unique)==atlas['arms']['U']['distinct_pairs']==43
    receipts=[]
    for key,r in unique.items():
        M=model(m=r['m'],s=r['s'],edges=[(0,r['k'])]);B=unary(M,1+max(r['t1'],r['t2']));left,right=B[r['t1']],B[r['t2']]
        assert not left&right and [left.bit_count(),right.bit_count()]==[r['n1'],r['n2']]
        receipts.append(dict(facts=[list(key[1:3]),list(key[3:5])],glyph=key[0],model=M,sets=[str(left),str(right)],deletion_minimal='Each single fact has a pure-C physical witness: use source0and place glyph at(bank[0]+time)mod83inD0.'))
    write(R/'CORE_REPLAY1110.json',dict(status='PASS',inherited1104_cores=6,inherited1107_distinct_pair_cores=len(receipts),cores=receipts,bulk_path=str(path),scope='Explicit inherited certificates only, authorized Stage1calibration; no full Eye packet read or target model fitting.',read_only_other_clone=True))
    clock('stage1_core_supplement_complete',pair_cores=len(receipts));checkpoint('replay all43 inherited1107 pair core types before Eye access')
if __name__=='__main__':main()
