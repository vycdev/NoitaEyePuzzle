"""Compact artifact, preservation and task closeout receipts."""
from pq1274_common import *
def run():
 clock('closeout_before');p=read(R/'PROTOCOL.json');summary=read(R/'SUMMARY.json');replay=read(R/'REPLAY.json')
 assert replay['passed'] and summary['free_moves_rejected']
 for v in p['code_pins']:assert pin(ROOT/v['path'])==v
 for rel in ('AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json','research-map.html'):
  assert (ROOT/rel).read_bytes()==subprocess.check_output(['git','show','HEAD:'+rel],timeout=30),rel
 assert len(read(R/'TIES.json')['cells'])==98
 assert read(R/'SOURCE_SENSITIVITY.json')['raw_count_ratios_verified']
 files=[]
 for path in sorted(G.rglob('*')):
  if not path.is_file() or any(v in ('cache','tmp') for v in path.relative_to(G).parts):continue
  files.append(pin(path))
 dump('BULK_MANIFEST',dict(files=files,total_bytes=sum(f['bytes'] for f in files),regeneration='See REPRODUCE.md and frozen PROTOCOL; scripts/pq1274_restore.py restores public inputs without new source reservations.',scope='Only task-local generated/pq1274, excluding ephemeral cache/tmp; no private input or other-clone content.'))
 code=[pin(f) for f in sorted((ROOT/'scripts').glob('pq1274_*')) if f.is_file()]
 dump('CODE_PINS',dict(files=code))
 clocks=[json.loads(line) for line in (R/'CLOCK.jsonl').read_text().splitlines()]
 report=ROOT/'notes/POSTDIVTEXT_20261110.md'
 dump('CLOSEOUT',dict(start_utc=START.isoformat(),closeout_utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),limit_seconds=9000,all_elapsed_charged=True,minimum_free_bytes=min(c['free_bytes'] for c in clocks),worker_limit=2,numerical_workers=1,native_children='Foreground subprocess.run with timeouts, reaped before next batch; no detached jobs',reference_standin_packets=819260,main_packets=720896,pilot_packets=98364,text_only_stateless_packets=335872,eye_decoder_calls=0,eye_key_fits=0,readable_eye_text=False,recovery_gate_changed=False,preservation_check=True,notes_words=len(report.read_text().split()),facts_added=[44],solver_constraint_lines_added=3,new_tier2=False,source_sensitivity='Labelled descriptive post-main sensitivity because independent prose survives; tests and q-template estimates unchanged',frozen_implementation_correction='Before any reference: bool argument string False corrected to0; v1 retained alongside v1.1. No post-reference model or reference-generator change.',shared_map_or_ledger_edits=False))
 clock('closeout_checkpoint',bulk_files=len(files),bulk_bytes=sum(f['bytes'] for f in files))
if __name__=='__main__':run()
