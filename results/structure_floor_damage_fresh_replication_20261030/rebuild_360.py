"""Regenerate scientific records in a fresh owned directory and compare bytes."""
import sys,hashlib
import run_360 as R
original=R.G;R.G=original/'rebuild';R.G.mkdir(exist_ok=True)
for stage in ('pilot','main'):
 R.main_stage(stage,stage)
 for suffix in ('jobs.json','packets.jsonl','observations.jsonl','certificates.jsonl','tables.json','report.md','audit.json'):
  reference=original/((stage+'_final' if stage=='pilot' else 'main')+'_'+suffix);rebuilt=R.G/(stage+'_'+suffix)
  a=reference.read_bytes();b=rebuilt.read_bytes();assert a==b,(stage,suffix,hashlib.sha256(a).hexdigest(),hashlib.sha256(b).hexdigest())
R.dump(R.O/'REGENERATION_360.json',{'status':'PASS','destination':str(R.G),'convention':'UTF-8; JSONL compact sorted keys newline, JSON indented sorted keys newline','stages':['pilot','main'],'byte_equal':['jobs','packets including plaintext/key','observations including edits and passages','certificates','tables','report','independent audit receipt'],'regeneration':'seeds, source and key generation, independent physical forward/inverse checks, edits, detector, graph, certificates, validation, aggregation, report and independent graph audit rerun'})
