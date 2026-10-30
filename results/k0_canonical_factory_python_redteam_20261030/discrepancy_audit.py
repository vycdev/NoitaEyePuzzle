"""Post-stop first-field trace only; never reads/compares remaining IDs or scores.
No frozen implementation is changed, no scientific result regraded.
"""
import hashlib
import json
import sys
from pathlib import Path
sys.dont_write_bytecode=True
import factory as F
import pipeline as P
import run as R
import transport as T
OWN=Path(__file__).resolve().parent

def numeric_representations(a,b,path='$'):
    out=[]
    if isinstance(a,dict):
        for k in sorted(a):out+=numeric_representations(a[k],b[k],path+'.'+k)
    elif isinstance(a,list):
        for i,(x,y) in enumerate(zip(a,b)):out+=numeric_representations(x,y,f'{path}[{i}]')
    elif type(a)!=type(b) and a==b:
        out.append(dict(field=path,reconstructed_type=type(a).__name__,reference_type=type(b).__name__,reconstructed_token=F.canonical(a).decode(),reference_token=F.canonical(b).decode()))
    return out

def main():
    P.clock('post-stop first-EN divergence trace only')
    R.verify_freeze()
    result=json.loads((OWN/'RESULT.json').read_bytes());assert result['status']=='DISCREPANCY'
    dest=OWN/'generated/pilot';P.verify_seal(dest)
    q=P.rows(dest/'packets.jsonl')[0];assert q['trial']==398100006
    ref=T.selected_history(P.PROD/'generated/pilot/packets.jsonl',[398100006]);assert len(ref)==1;r=ref[0]
    # Repeat only the already successful prefix of the first comparison to
    # produce explicit hashes. Do not move on to H or score comparisons.
    physical=[]
    for field in ('trial','pt','key','S'):
        P.equal(q[field],r[field],'already matched physical '+field)
        b=F.canonical(q[field]);physical.append(dict(field=field,status='MATCH',bytes=len(b),reconstructed_sha256=hashlib.sha256(b).hexdigest(),reference_sha256=hashlib.sha256(F.canonical(r[field])).hexdigest()))
    a=F.canonical(q['Q']);b=F.canonical(r['Q']);assert q['Q']==r['Q'] and a!=b
    pos=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)
    representations=numeric_representations(q['Q'],r['Q'])
    z=dict(status='DISCREPANCY',scope='frozen serialized companion-field comparison, not a demonstrated scientific source/key/cipher disagreement',trial=398100006,layer='source companion Q canonical serialization',semantic_equality=True,canonical_bytes_equal=False,earliest_canonical_byte_offset=pos,reconstructed_byte_window=a[max(0,pos-32):pos+64].decode(),reference_byte_window=b[max(0,pos-32):pos+64].decode(),first_numeric_representation_difference=representations[0],numeric_representation_differences=len(representations),reconstructed_Q_sha256=hashlib.sha256(a).hexdigest(),reference_Q_sha256=hashlib.sha256(b).hexdigest(),physical_fields=physical,physical_projection_bytes=len(F.canonical(P.projection(q))),physical_projection_sha256=hashlib.sha256(F.canonical(P.projection(q))).hexdigest(),physical_groups_compared=1,physical_groups_matched=1,out_of_requested=8,fully_matched_packet_groups=0,pilot_groups_generated=2,remaining_historical_ids_not_compared=F.HISTORICAL_IDS[1:],H_score_E8_S2_joint_summary_comparison='NOT REACHED',no_after_comparison_factory_scoring_serialization_change=True,stop_rule='At first substantive/frozen comparator mismatch preserve trace and stop; do not repair to exposed case or proceed to remaining IDs',binding_stop_retained=True)
    P.save(OWN/'SERIALIZATION_DISCREPANCY.json',z)
    P.clock('first divergence trace checkpoint; remaining historical comparisons remain stopped')
    print(json.dumps({k:z[k] for k in ['status','trial','earliest_canonical_byte_offset','first_numeric_representation_difference','physical_groups_matched','fully_matched_packet_groups']}))
if __name__=='__main__':main()
