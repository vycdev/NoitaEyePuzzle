"""Run only after independently extracted main vectors have been sealed."""
import sys,json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;root=O.parents[1];main=O/'MAIN_TABLE_SEALED.json'
assert main.exists() and (O/'VECTOR_SEAL.json').exists()
sys.path.insert(0,str(root/'results/discriminator_ceiling_v2_20261029'))
from features import features
runs=json.loads(main.read_text());diff=[];count=0
for r in runs:
    rows=[json.loads(x) for x in Path(r['packets']['path']).read_text().splitlines()];carriers=json.loads(Path(r['vectors']['path']).read_text())
    for q,c in zip(rows,carriers):
        v,_=features(q['S'],H=q['H']);count+=1
        for name,x in c['vector'].items():
            y=v[name];delta=float(x)-float(y)
            if abs(delta)>1e-12:diff.append(dict(packet=count,name=name,independent=x,producer=y,difference=delta))
(O/'PRODUCER_COMPARISON.json').write_text(json.dumps(dict(packets=count,feature_comparisons=count*40,tolerance=1e-12,differences=diff),indent=2)+'\n')
