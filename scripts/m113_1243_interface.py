"""Document the nonce confound without regrading or repeating an Eye census."""
from m113_1243_models import *
from m113_1243_tail_models import hash_cells,nonce as core_nonce
def main():
    setup();clock('reference_interface_audit');cases=read(G/'actual_cases.json');eye=read(ROOT/cases[0]['input']['path'])['ct'];rows=[]
    for c in cases:
        ct=read(ROOT/c['input']['path'])['ct'];diff=[dict(cell=[b,t],Eye=eye[b][t],other=ct[b][t])for b,t in sorted(protected())if ct[b][t]!=eye[b][t]]
        rows.append(dict(packet=c['label'],protected_differences=diff,canonical_field_differences=sum(ct[b][t]!=eye[b][t]for b,t in hash_cells()),payload_differences=sum(ct[b][t]!=eye[b][t]for b,t in data_cells(0)),initial_nonce_same=nonce(ct,0)==nonce(eye,0),tail_core_nonce_same=core_nonce(ct,12)==core_nonce(eye,12)))
    assert all(r['canonical_field_differences']==0 and r['tail_core_nonce_same']for r in rows)
    dump('REFERENCE_INTERFACE_AUDIT1243',dict(utc=utc(),rows=rows,initial_field_cells=len(protected()),tail_hash_cells=len(hash_cells()),finding='Seven original parents change body1cell57, a non-S3 entry cell included in the original public-field hash. All canonical first49+S3cells are identical. Fresh shuffles already keep the complete original field fixed. Therefore initial parent deaths partly compare distinct hash nonces, while the required fresh-shuffle threshold remains an effective safeguard. No initialEYE_CONTRAST occurred; all original results stay unchanged. Tail prospectively hashes only canonical preserved cells so every contrast packet shares its nonce. This is an exposed comparison limitation and a newly frozen design, not a posthoc regrade.'))
    checkpoint('document entry-salt confound and canonical-field-identical tail framing')
if __name__=='__main__':main()
