import json,bisect,hashlib,datetime
from pathlib import Path
from pipeline import load
P=Path(__file__).resolve().parent;o=json.loads((P/'generated/run1/census.json').read_text());sp,train,cal,arms=load();ordered=sorted(o['calibration']);rows=[]
for uid,raw,s in zip(sp['calibration'],cal,o['calibration']):
 num=1+len(ordered)-bisect.bisect_left(ordered,s);rows.append({'id':uid,'raw':raw,'score':s,'numerator_inclusive_self':num,'denominator':257,'decision_descriptive':num/257<=.01,'ties':bisect.bisect_right(ordered,s)-bisect.bisect_left(ordered,s),'threshold_distance':num/257-.01})
p=P/'generated/CALIBRATION_SUPPLEMENT.json';p.write_text(json.dumps(rows,indent=2)+'\n');b=p.read_bytes();(P/'SUPPLEMENT_SEAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'path':str(p.relative_to(P)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'timing':'post historical comparison; calibration self-ranks descriptive, not test p-values'},indent=2)+'\n')
