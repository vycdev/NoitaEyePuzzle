"""Disk-reloading finalizer: compare semantic artifacts to a clean regenerated stream."""
import json,hashlib
from pathlib import Path
import runner345 as R

def finalize(packet,ids,scores,clean):
 rows=R.load(Path(packet),ids);other=R.load(Path(clean),ids)
 if rows!=other:raise ValueError('source, action, packet or null differs from independently regenerated seed stream')
 name='finalize_scratch';R.process(Path(packet),ids,name)
 recomputed=json.loads((R.G/(name+'_scores.json')).read_text());claimed=json.loads(Path(scores).read_text())
 if recomputed!=claimed:raise ValueError('claimed scores do not match recomputed disk rows')
 return {'packet_count':len(rows),'sha256':hashlib.sha256(Path(packet).read_bytes()).hexdigest(),'score_sha256':hashlib.sha256(Path(scores).read_bytes()).hexdigest()}
