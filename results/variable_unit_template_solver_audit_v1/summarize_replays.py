import json
from pathlib import Path
root=Path('scratch/variable_unit_template_solver_v1')
c=json.loads((root/'controls_result.json').read_text(encoding='utf-8'))
print('controls', c.get('status'), c.get('case_count'), c.get('selector_controls'))
for i in range(3):
 d=json.loads((root/f'case_{i}_result.json').read_text(encoding='utf-8'))
 print('fixture', i, {k:d.get(k) for k in ('status','status_matches_prior_lazy','prior_lazy_status','nodes','elapsed_seconds','all_returned_witnesses_literal_verified','planted_key_exact','plaintexts_exact','planted_offsets_exact','template_candidate_starts','template_body_index','template_token_start','template_token_width','template_repeat_constraints','template_threshold')})
