"""Final metadata checks; no scientific inputs beyond owned receipts."""
from common737 import *
import ast

clock('final_delivery_checks_before',delivery=True)
for p in D.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
for p in D.glob('*.json'):json.loads(p.read_text())
for s in ['STAGE1_FREEZE.json','PRE_TOY_SEAL.json','STAGE2_FREEZE.json']:checkseal(s)
for p in ['STANDALONE_REPRODUCTION.json','MARKDOWN_RENDER_QA.json','QUEUE_REVIEW.json']:assert load(D/p)['status']=='PASS'
files=[pin(p) for p in sorted((G).rglob('*')) if p.is_file()]
save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),scope='Own ignored fixed-fixture reproduction, table rebuilds, HTML rendering, authenticated committed receipt copy, initial import cache. No natural sources, raw Eye data or plaintext bulk.'))
save('FINAL_CODE_SEAL.json',dict(files=[pin(p) for p in sorted(D.glob('*.py'))],scientific_prior_seals_unchanged=True))
protected=['notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html']
assert not subprocess.check_output(['git','diff','HEAD','--',*protected],cwd=ROOT)
paths=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT,text=True).splitlines()
assert all(p.startswith('results/marathon36_20261030/') or p in ('notes/MARATHON36_20261030.md','notes/pending/step737_IDEAS_ROWS.md') for p in paths)
save('DELIVERY_CHECKS.json',dict(status='PASS',syntax_checked=len(list(D.glob('*.py'))),all_compact_JSON_parsed=True,standalone_reproduction='PASS',actual_Markdown_HTML_render='PASS',canonical_tables_rebuilt='PASS',private_or_raw_inputs_read=0,new_Eye_statistics=0,source_blocks=0,scoreboard_delta={},own_files_only=['results/marathon36_20261030/','notes/MARATHON36_20261030.md','notes/pending/step737_IDEAS_ROWS.md'],shared_ledger_map_README_AGENTS='No edits',artifact_budget='Run on exact staged additions before commit; ARTIFACT_BUDGET.json records the result',Git_delivery='Authorized commit and git push origin main follow this receipt; outcome in Git history/executor tool record.'))
clock('final_delivery_checks_checkpoint',delivery=True)
print(json.dumps(dict(generated_files=len(files),generated_bytes=sum(p['bytes'] for p in files))))
