"""Compact frozen1015 grade and the exact unresolved Noita decoy calls."""
import sys
sys.dont_write_bytecode=True
import json
from pathlib import Path
from lj1050_common import OUT,read,write,sha,utc

def main():
    col=read(OUT/'COLLECTED1015.json');source=Path(col['source'])
    result=read(source/'RESULT.json');caps=[]
    assert col['calls']==3904 and col['remaining']==0 and col['keys']==0
    for item in result['capped_ranks']:
        index=result['completed_calls'].index(item['call'])
        row=read(source/'calls'/f'{index:06d}.json')
        raw=[json.loads(line) for line in (source/row['output_path']).read_text().splitlines()]
        assert sha(source/row['output_path'])==row['output_sha256']
        assert not row['exhaustive'] and row['hits']==0
        caps.append(dict(item,status=row['status'],exhaustive=False,hits=0,
            engine_summary=raw[-1],input_sha256=row['input_sha256'],
            output_sha256=row['output_sha256'],canonical_sha256=row['semantic_output_sha256']))
    assert len(caps)==3 and all(x['arm']=='TT_A30' and x['status']=='UNKNOWN' for x in caps)
    write(OUT/'GRADE1015_1050.json',dict(utc=utc(),
        status='NO_KEY_WITH_THREE_UNRESOLVED_D1_DECOYS',real_new_calls=564,
        real_exhaustive_empty=564,real_keys=0,matched_eye_parent_nulls_exhaustive_empty=800,
        decoy_calls=3340,decoy_exhaustive_empty=3337,decoy_keys=0,decoy_caps=caps,
        readable=False,signal=False,family_exclusion=False,
        rule='Frozen1015: compare all real hits against authenticated Eye-parent nulls and D1/D2; any emitted legal key requires nine-body review. Capped negative decoys are UNKNOWN and receive no absence credit or automatic retry.'))
    print('Frozen1015 grade: zero keys; 564 real and 3337 decoy calls exhaustive EMPTY; three D1 UNKNOWN caps')

if __name__=='__main__':
    main()
