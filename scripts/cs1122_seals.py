"""Lossless compact receipts for owned raw search-output seals."""
from cs1122_common import *
def compact():
    clock('stage2_compact_seals_before');done=[]
    for name in ['RUNG18_OUTPUT_SEAL1122.json','PILOT_OUTPUT_SEAL1122.json']:
        path=R/name
        if not path.exists():continue
        x=read(path)
        if 'rows' not in x:continue
        full=G/'seals'/name;full.parent.mkdir(parents=True,exist_ok=True);full.write_bytes(path.read_bytes())
        write(path,dict(output=pin(full),calls=len(x['rows']),skips=len(x['skips']),before_answer_evaluation=True,lossless_receipt='Complete original bytes retained in ignored bulk; this pin binds them. No result, input, cap, verdict, key or order changed.'))
        done.append(dict(receipt=str(path.relative_to(ROOT)),bulk=pin(full)))
    write(R/'SEAL_STORAGE1122.json',dict(status='LOSSLESS_COMPACTION',rows=done,qualification='Full all-rung seal exceeds the1MiBartifact limit. Compact receipt plus SHA256/size preserves exact output bytes. Existing committed151/52seals remain untouched.'))
    clock('stage2_compact_seals_complete',receipts=len(done));checkpoint('stage2 compact large output seals without changing search bytes')
if __name__=='__main__':compact()
