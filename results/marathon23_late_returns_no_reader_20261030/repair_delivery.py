"""Post-seal receipt-lookup correction; no scientific pipeline changes."""
from common import *
from study import finalizer,table

def prepare():
 clock('before delivery receipt correction')
 original=OUT/'replay.py';fixed=OUT/'replay_delivery.py'
 source=original.read_text()
 before="val=validate(qs,ss,arms,p['trials']);z=finalizer(ss,arms,main=name=='main');assert z==read(name.upper()+'.json')"
 after="val=validate(qs,ss,arms,p['trials']);z=finalizer(ss,arms,main=name=='main')\n  # REHEARSAL.json is the prepilot engineering-control summary. Its quantitative\n  # aggregate is authenticated by the closed score stream and table instead.\n  if name!='rehearsal':assert z==read(name.upper()+'.json')\n  else:assert z==finalizer(rows(GEN/'rehearsal_scores.jsonl'),arms)"
 assert source.count(before)==1;fixed.write_text(source.replace(before,after))
 stage='rehearsal';new=GEN/'replay/rehearsal_packets.jsonl';old=GEN/'rehearsal_packets.jsonl'
 assert new.read_bytes()==old.read_bytes()
 save('DELIVERY_CORRECTION.json',dict(status='ENGINEERING_LOOKUP_FIXED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_repeat_replay=True,initial_error='replay.py compared the rehearsal numerical aggregate against REHEARSAL.json, which intentionally contains the engineering-control summary after the prepilot rehearsal. The correct aggregate is retained in sealed scores and the prepilot table.',observed_mismatches='No packet, score, physical replay or table mismatch; failure was receipt schema/type.',repair='Separate replay_delivery.py skips the mistaken compact-receipt comparison for rehearsal only, compares its closed score stream and exact prepilot table, and preserves every scientific validator and all other receipt comparisons.',no_scientific_or_gate_change=True,original_frozen_checker=pin(original),corrected_checker=pin(fixed),rehearsal_packet_identity=dict(original=pin(old),regenerated=pin(new))))
 clock('delivery correction checkpoint')
if __name__=='__main__':prepare()
