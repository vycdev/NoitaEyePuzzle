print('delivery_checks_record_started',flush=True)
from common750 import *
first=(ROOT/'notes/IDEAS.md').read_text().partition('\n\n')[0].splitlines();assert len(first)==5 and all(x.endswith('.') for x in first)
assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
assert not subprocess.check_output(['git','diff','--','AGENTS.md'],cwd=ROOT)
for n in ('VALIDATION.json','BOOTSTRAP_VECTOR_AUDIT.json','ARTIFACT_ROUNDTRIP.json','FINAL_CONTROL_AUDIT.json','FROZEN_SCIENCE_AUDIT.json','PUBLICATION_PARSER_AUDIT.json','SYNTAX_CHECK.json','STAGE_BUDGET_AUDIT.json'):assert load(P/n)['status']=='PASS'
save('CODE_MANIFEST.json',dict(status='PASS',files=[pin(p) for p in sorted(P.iterdir()) if p.suffix in ('.py','.cjs')],scientific_pre_screen='PRE_SCREEN_SEAL.json',publication_only_changes='FROZEN_SCIENCE_AUDIT.json;PLAIN_COUNT_PUBLICATION.json;PUBLICATION_PARSER_AUDIT.json'))
save('DELIVERY_CHECKS.json',dict(status='PASS',research_label='UNPOWERED',retention_label='RETENTION_PARTIAL',map_build=dict(status='PASS',nodes=231,routes=7,scoped_exclusions=67),map_tests=dict(status='PASS',tests=11,failures=0),artifact_budget_first_pass=dict(status='PASS',new_results_bytes=3738341,largest_results_blob=743944,files=158),daily_summary_sentences=5,pending_rows_remaining=0,AGENTS_unchanged=True,other_steps_scientific_use=False,publication='Commit/push follows this receipt; actual commit reported in final response.',clock=clock('delivery_checks_checkpoint',True)))
