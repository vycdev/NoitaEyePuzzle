"""Rehearsable, fail-closed exporter for missing, duplicate, and discrepancy cases."""
import json
from pathlib import Path

def export(rows,expected,path):
 identities=[r['uid'] for r in rows];seen=set(identities)
 missing=sorted(expected-seen);extra=sorted(seen-expected)
 state='COMPLETE' if len(seen)==len(identities) and not missing and not extra else 'INCOMPLETE'
 result={'status':state,'rows':len(rows),'missing':missing,'extra':extra,'duplicates':len(identities)-len(seen),'eye_evaluations':0}
 Path(path).write_text(json.dumps(result,indent=2)+'\n');return result

def discrepancy(path,error):
 result={'status':'DISCREPANCY','error':str(error),'eye_evaluations':0};Path(path).write_text(json.dumps(result,indent=2)+'\n');return result
