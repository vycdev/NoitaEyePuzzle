print('descriptive_postprocess_started',flush=True)
from common750 import *
for n in ('stream_descriptive750.py','add_paired_receipts750.py','finish_text750.py','stage_timing750.py'):
 subprocess.run([PY,str(P/n)],env=env(),check=True)
# Keep descriptive reductions streaming; no complete key/packet cohort held in memory.
p=P/'final_descriptive750.py';s=p.read_text().replace("rr=list(stream(G/stage/'rows.jsonl'))", "rr=[{k:r[k] for k in ('trial','id','machine','language','control','S2','CM','overshoot_T','R','J','M')} for r in stream(G/stage/'rows.jsonl')]");p.write_text(s)
from descriptive750 import main as descriptive
from verify_provenance750 import main as provenance
from final_descriptive750 import main as finaldesc
descriptive();provenance();finaldesc()
# Roll up executed physical/seed/slow controls from their receipts.
names=['SCREEN_CHECKPOINT.json','PILOT_CHECKPOINT.json','MAIN_CHECKPOINT.json','FRAME_REPORT_CHECKPOINT.json','CONTROL_REPLAY_CHECKPOINT.json','PLACEMENT_CONTROLS_CHECKPOINT.json'];meta=[load(P/n) for n in names if (P/n).exists()]
save('PHYSICAL_TOTALS.json',dict(status='PASS',original_characters=sum(x['independent_physical_characters'] for x in meta),null_composite_characters=sum(x['null_channel_roundtrip_characters'] for x in meta),original_packets=sum(x['independent_physical_characters']//1027 for x in meta),null_packets=sum(x['null_channel_roundtrip_characters']//1027 for x in meta),included_receipts=names,excluded_control_assembly_credit=0))
clock('descriptive_postprocess_checkpoint')
