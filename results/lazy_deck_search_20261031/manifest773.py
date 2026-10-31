print('773_MANIFEST_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
clock('delivery_manifest_before')
inputs=[REPO/x for x in ['results/key_selected_return_20261031/boot754.py','results/solver_portfolio_eye_20261031/watch765.cpp','results/low_density_discovery_20261031/M5_LANDSCAPE_ROWS.json','notes/LOW_DENSITY_DISCOVERY_20261031.md','notes/SOLVER_PORTFOLIO_EYE_20261031.md','notes/DIFFERENTIAL_REJOIN_20261029.md','notes/DIFFERENTIAL_INFORMATION_REDTEAM_20261029.md','notes/DIFFERENTIAL_CRIB_SOLVER_20261029.md','notes/KNOWN_TEXT_DECK_RUNG_20261029.md','notes/CIPHERTEXT_ONLY_N11_LAZY_PATH_DISCOVERY_20261030.md','notes/LAZY_INVERSE_CARD_INDEPENDENT_CHECK_20261030.md','notes/WF_FROZEN_EYE_RUN_20261030.md','notes/CLEAN_CLASS_CORNER_20261031.md']]
save('READ_PROVENANCE.json',dict(pinned=[dict(path=str(p.relative_to(REPO)),sha256=sha(p)) for p in inputs],lane1_stream='/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl',lane1_selected_line_hashes=sorted({r['line_sha256'] for r in read('FULL_SIZE_ROWS.json') if 'line_sha256' in r}),ledger_read_scope='Only targeted row104c and named follow-up/736 handoff ranges of notes/IDEAS.md; no shared-ledger hash or write.',forbidden_steps_read=False,private_or_raw_eye_read_or_hash=False))
files=[]
for p in sorted((ROOT/'generated').rglob('*')):
 if p.is_file() and not p.name.startswith('manifest'):files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),bulk_ignored=True,lane1_bulk_not_copied=True,excluded_supervisor_logs='manifest* launch logs and watchdog receipts can be live during this snapshot; all scientific bulk is included'))
save('CODE_MANIFEST.json',[dict(path=p.name,bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(ROOT.iterdir()) if p.is_file() and p.suffix in ['.py','.cpp','.md']])
clock('delivery_manifest_checkpoint')
