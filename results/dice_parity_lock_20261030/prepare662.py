from common662 import *
import shutil
old=ROOT/'results/dice24_corner_forward_replication_v2_20261030'
for name in ('source.cjs','core.cjs','k0.cjs','encoders.cjs','tc109.cjs','block_null.cjs','machines523.cjs','detector.cjs','graph646.py','lag646.py','physical646.py','discover646.cjs'):
    shutil.copyfile(old/name,P/name)
# Copy the frozen algebra and factory; only extend the two declared sampling pools.
s=(ROOT/'results/marathon30_nondeck_machines_20261030/design523.py').read_text().split('def main():')[0]
s=s.replace('from common523 import *','from common662 import *').replace('523000000','662000000')
s=s.replace('def prototype(name,A,toyN=None):','def prototype(name,A,toyN=None,replica=0):').replace("seed('prototype',name,A,toyN)","seed('prototype',name,A,toyN,replica)")
s=s.replace("elif name=='DICE24':kinds=", "elif name in ('DICE24','DP24'):kinds=")
s=s.replace("if toyN is None and name=='DICE24' and g['kind']=='C11'", "if toyN is None and name in ('DICE24','DP24') and g['kind']=='C11'")
s=s.replace("if j==route[a]:pool=", "if toyN is None and name=='DP24' and g['kind']=='S4':pool=list(range(1,g['n']))\n            if j==route[a]:pool=")
(P/'design662.py').write_text(s)
for source,dest in [(ROOT/'results/marathon33_20261030/machines650.cjs',P/'batch662.cjs'),(ROOT/'results/marathon33_20261030/vendor632/reused611/machines599.cjs',P/'rail662.cjs'),(ROOT/'results/marathon33_20261030/vendor632/reused611/constructions599.cjs',P/'constructions662.cjs'),(ROOT/'results/marathon33_20261030/vendor632/reused611/vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs',P/'tapes662.cjs')]:
    shutil.copyfile(source,dest)
from design662 import prototype
prototypes=[]
for name in ('DICE24','DP24','HARP83','LOCK18','DUET83'):
    for A in (27,30):
        for replica in range(4):
            k=prototype(name,A,replica=replica);k['replica']=replica;prototypes.append(k)
save(P/'PROTOTYPES.json',dict(namespace=662000000,prototypes=prototypes))
# Record exact copies and dependency/corpus pins without opening Eye inputs.
closure=json.loads((old/'PIPELINE_INPUT_CLOSURE.json').read_text())
pins=[]
for row in closure['files']:
    path=ROOT/row['path']
    if not path.exists():raise FileNotFoundError(path)
    assert sha(path)==row['sha256'],row['path'];pins.append(row)
save(P/'INPUT_PINS.json',dict(files=pins,copied={name:sha(old/name) for name in ('source.cjs','core.cjs','k0.cjs','encoders.cjs','tc109.cjs','block_null.cjs','machines523.cjs','detector.cjs','graph646.py','lag646.py','physical646.py','discover646.cjs')}))
