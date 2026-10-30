import json,hashlib,shutil,datetime
from pathlib import Path
P=Path(__file__).resolve().parent; G=P/'generated'; F=G/'factory'; old=Path('results/k0_nat_cohort_transfer_calibration_20261030')
manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text())
for x in manifest['files']:
 if not x['path'].startswith('generated/factory/'):continue
 p=P/x['path']; b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],p
books=json.loads((F/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
assert [x['language'] for x in books]==['en']*3+['fi']*6
assert [x['book'] for x in books]==[1400,1342,5186,11940,13691,13920,36190,7000,45046]
for b in books:
 p=Path(b['path']); data=p.read_bytes();assert len(data)==b['bytes'] and hashlib.sha256(data).hexdigest()==b['sha256'],p
 dest=F/b['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
def jobs(start,n):
 nexts=[start+(i-start)%9 for i in range(9)]; out=[]
 for c in range(n):
  for s in range(4):
   for residue in ((4*c+s)%3,3+(4*c+s)%6):
    t=nexts[residue];nexts[residue]+=9;out.append(dict(trial=t,cohort=c))
 return out
for name,start,n in [('JOBS',515100000,48),('PILOT_JOBS',515000000,3)]:
 j=jobs(start,n); assert len({x['trial'] for x in j})==8*n
 counts=[sum(x['trial']%9==i for x in j) for i in range(9)]
 assert counts==([64]*3+[32]*6 if n==48 else [4]*3+[2]*6),counts
 (P/(name+'.json')).write_text(json.dumps(j,indent=2)+'\n')
(P/'BOOKS.json').write_text(json.dumps(books,indent=2)+'\n')
print('factory pins verified; books and quotas verified')
