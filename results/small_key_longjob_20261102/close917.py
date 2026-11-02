from common917 import *
checkpoint('final_close_before');t=time.monotonic();h=read(R/'HELDOUT.json');assert h['label']=='READABILITY_FAILS';assert read(R/'RECHECK.json')['pass_recheck'];assert not (ROOT/'results/longjob/generated/REQUEST.json').exists();freeze=read(R/'READABILITY_FREEZE.json');assert sha(R/'READABILITY_V3.md')==freeze['rule_sha256']
for n,v in freeze['source_pins'].items():assert sha(R/n)==v,(n,'FROZEN_PIN_CHANGED')
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)))
write(R/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),regeneration='REPRODUCE.md; use fresh task-owned directory, never overwrite this frozen run'))
charge('final_manifest',time.monotonic()-t)
used=sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines());now=datetime.datetime.now(datetime.timezone.utc);write(R/'CLOSE.json',dict(label=h['label'],start_utc=START.isoformat(),end_utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),awake_limit_seconds=14400,machine_seconds=used,machine_limit_seconds=3000,request_written=False,gate_generated=False,longjob_program_built=False,maximum_numerical_workers=1,helper_processes_remaining=0,raw_eye_reads=0,private_reads=0,shared_files_edited=False,rule_sha256=freeze['rule_sha256'],stage0_completed=True,stage1_completed=True,stage2_3_4='not entered: explicit task stop on readability failure'))
checkpoint('final_close_complete',label=h['label'],machine_seconds=used,request_written=False)
