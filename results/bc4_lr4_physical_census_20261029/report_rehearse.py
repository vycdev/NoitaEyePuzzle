from census import *
from report249 import publish
p=GEN/'report_rehearsal_validation.json';p.write_text(json.dumps(dict(status='PASS',packets=12,characters_per_direction=12324,structure_packets=4,replayed_groups=2)))
publish(GEN/'fixture249_final/SUMMARY.json',p,GEN/'report_rehearsal')
assert (GEN/'report_rehearsal/REHEARSAL_REPORT.md').exists() and (GEN/'report_rehearsal/COMPARISON249.json').exists()
save('REPORT_REHEARSAL.json',dict(status='PASS',source='saved fixture scores; 2 groups, no scientific credit',actual_report_and_comparison_paths=True))
