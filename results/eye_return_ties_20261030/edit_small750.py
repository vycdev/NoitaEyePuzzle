from common750 import *
p=P/'audit_geometry750.py';s=p.read_text().replace("w4 expanded sites beyond64 have no member in five1-64 lag bins; only five-bin per-pair counts are permuted, with exact realizations and global-closure losses listed. Report-only, no dial selection or label influence.", "Expanded sites beyond64 use a65-to-end tail bin; per-pair counts match before global closure. Actual closure deficits are listed. Report-only, no dial selection or label influence.");p.write_text(s)
p=P/'controls750.py';s=p.read_text().replace("from study750 import *", "from study750 import *");p.write_text(s)
# Record launcher-only interruptions: these produced no Python trace or measurements.
x=load(P/'REPAIRS.json');x['preblock_no_value'].append(dict(reason='Two shell heredoc launchers were interrupted before Python started; direct absolute-path invocations completed. No process outside own tool sessions touched; no measured values changed.'));save('REPAIRS.json',x)
