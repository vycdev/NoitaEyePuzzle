import json
from pathlib import Path
p=json.loads(Path('results/lzw_reset_design_v2/COMPLETION_SIDECAR.json').read_text(encoding='utf-8'))
print(json.dumps({'status':p['status'],'exit_code':p['driver_exit_code'],'error_type':p['driver_error_type'],'saved_result_sha256':p['saved_result_sha256'],'period_search':p['period_search']},sort_keys=True))
