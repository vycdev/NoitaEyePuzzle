import json
from pathlib import Path
x=json.loads(Path('scratch/variable_unit_template_solver_v1/controls_result.json').read_text(encoding='utf-8'))
print(json.dumps({'all_statuses_ok':all(s['ok'] for s in x['statuses']),'matched':sum(s['actual']=='MATCHED_FINITE_SOURCE' for s in x['statuses']),'excluded':sum(s['actual']=='EXCLUDED_FINITE_SOURCE' for s in x['statuses']),'literal_verified_matches':x.get('literal_verified_matches'),'node_cap':x.get('node_cap')},sort_keys=True))
