from pathlib import Path
import json
p=Path('scratch/preserve_variable_joint_audits_v1.py')
s=p.read_text(encoding='utf-8')
s=s.replace('audit_preservation_STARTED.json','audit_preservation_v2_STARTED.json')
s=s.replace('audit_preservation.json','audit_preservation_v2.json')
s=s.replace('freeze_start.py','freeze_started.py')
s=s.replace("with dst.open('xb') as f:f.write(raw)","if dst.exists():\n            if dst.read_bytes()!=raw:raise ValueError('Existing archive differs: '+str(dst))\n        else:\n            with dst.open('xb') as f:f.write(raw)")
q=Path('scratch/preserve_variable_joint_audits_v2.py')
with q.open('x',encoding='utf-8') as f:f.write(s)
with Path('results/variable_units_joint_followup_v1/audit_preservation_FAILURE.json').open('x',encoding='utf-8') as f:
    json.dump({'status':'FAILED_PARTIAL_COPY','terminal':'4a5e95','reason':'Preserver mistyped freeze_started.py as freeze_start.py. Four exact files copied before failure; v2 verifies/reuses those bytes and copies remaining named artifacts. No experiment ran.','repair_command_parser_failure':'bcf773; PowerShell parser rejected embedded quoting before execution; repaired with saved Python source.'},f,indent=2)
