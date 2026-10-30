#!/usr/bin/env python3
import json,hashlib,shutil
from pathlib import Path
import comparator_330_reference as comparator
R=Path(__file__).resolve().parent;G=R/'generated';root=R.parent.parent
result=comparator.compare(R/'AUDIT.json');d=json.loads((R/'AUDIT.json').read_text());p=json.loads((R/'PILOT.json').read_text())['rows'];seal=json.loads((R/'OUTPUT_SEAL.json').read_text());sealed=(G/'independent_report'/'report.md').read_text();assert comparator.h(G/'independent_report'/'report.md')==seal['report']
table=['| Seed | N | Status | Native search seconds | Whole worker seconds | Variables / clauses |','| --- | ---: | --- | ---: | ---: | --- |']
for row in d['rows']:
 table.append('| {} | {} | {} | {:.3f} | {:.3f} | {:,} / {:,} |'.format(row['seed'],row['n'],row['status'],row['solver_s'],row['process_s'],row['variables'],row['clauses']))
supp=(R/'SUPPLEMENT_TEMPLATE.md').read_text().format(pilot0=p[0]['solver_s'],pilot1=p[1]['solver_s'],whole0=p[0]['process_s'],whole1=p[1]['process_s'],case_table='\n'.join(table))
text=sealed+'\n## Post-seal comparison and checks\n\n'+supp
target=root/'notes'/'CYCLE3_THREE_BODY_SCALING_REPLICATION_20261030.md'; assert text==target.read_text()
out=G/'delivery_rebuild';shutil.rmtree(out,ignore_errors=True);out.mkdir();(out/'report.md').write_text(text)
(R/'DELIVERY_REBUILD.json').write_text(json.dumps({'full_delivered_report_byte_match':True,'method':'independent sealed report renderer and comparator; supplemental fixed prose template and independently rendered audited rows and pilot timings','report_sha256':hashlib.sha256(text.encode()).hexdigest(),'audit':result},indent=2,sort_keys=True)+'\n')
