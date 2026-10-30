"""Mechanical preservation only after the control stop; never scores main rows."""
from common726 import *
sys.path.insert(0,str(D/'reused705'))
import analysis705 as B
sys.path.insert(0,str(D/'reused705/reused611'))
from second599 import verify
def main():
    clock('delivery_partial_physical_before',True);parents={};chars=originals=nulls=0
    for p in rows(G/'main_packets.jsonl'):
        if p['control']:
            B.T.S.null_verify(p,parents[p['parent_id'],p['trial']]);nulls+=1
        else:
            chars+=verify(p);originals+=1;parents[p['id'],p['trial']]=p
    assert not (G/'main_rows.jsonl').exists()
    save('PARTIAL_MAIN_PRESERVATION.json',dict(status='PASS_MECHANICAL_ONLY',originals=originals,independently_reencrypted_and_decoded_characters=chars,completed_nulls_verified=nulls,scored_rows=0,partial_main=pin(G/'main_packets.jsonl'),scope='No detector, floor, R/J/M, occupancy, corner or E computation on the stopped main. Not a finished cohort and no main rate estimate.'))
    clock('delivery_partial_physical_checkpoint',True)
if __name__=='__main__':main()
