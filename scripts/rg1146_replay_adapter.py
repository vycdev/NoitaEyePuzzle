"""JSON-container adapter for replay receipts; no frozen fit is repeated.

The strict law returns tuple-valued run coordinates in memory; its saved JSON
contains lists. Compare their JSON forms. The frozen generator and solver are
unchanged. This helper was added after the reporting assertion, not to tune a
model, plant, selected output or verdict.
"""
import json
import sys
from rg1146_admin import OUT,BULK,dump,clock
from rg1146_nulls import strict_null


def canonical_null(parent,seed):
    child,meta=strict_null(parent,seed)
    return child,json.loads(json.dumps(meta))


def eye():
    clock('Stage4 complete JSON-normalized null replay receipt')
    parent=json.loads((BULK/'eye/packet.json').read_text());rows=[]
    for seed in range(1146300000,1146300004):
        child,meta=canonical_null(parent,seed)
        assert child==json.loads((BULK/f'eye/null{seed}.json').read_text())
        assert meta==json.loads((BULK/f'eye/nullmeta{seed}.json').read_text())
        rows.append(dict(seed=seed,exact_packet_equal=True,canonical_metadata_equal=True))
    dump(OUT/'EYE_NULL_SEED_REPLAY1146.json',dict(rows=rows,agreements=4,raw_rereads=0,
         assertion_repair='Normalize tuples/lists through JSON; all85 frozen Eye/null calls already completed and were not rerun. No scientific runtime changed.'))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='eye':eye()
    else:
        import rg1146_replay as replay
        replay.strict_null=canonical_null
        replay.run();replay.manifest()
