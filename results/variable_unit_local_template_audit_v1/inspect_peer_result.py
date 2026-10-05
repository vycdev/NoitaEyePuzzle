import json
from pathlib import Path
p=Path('scratch/variable_unit_local_template_v1/attempt_03/result.json')
d=json.loads(p.read_text(encoding='utf-8'))
print(json.dumps({k:d.get(k) for k in ('schema','status','frozen_template_policy','sieve_semantics','exhaustive_soundness','synthetic_source_profiles','natural_fixture_template_selections','limits')},ensure_ascii=False,sort_keys=True))
