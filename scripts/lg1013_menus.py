import sys;sys.dont_write_bytecode=True
"""Read-only menu union and explicit calibration eligibility; no Eye values."""
from lg1013_common import *
def locate(rel):
 return next(root/rel for root in [ROOT,LANE1,LANE2]if(root/rel).exists())
def build(A,shape):
 real=[];seen=set();pins=[]
 def add(origin,path,rows):
  pins.append(dict(path=str(path),sha256=sha(path)))
  for i,row in enumerate(rows):
   prefix=[(s or'')[:n]for s,n in zip(row['prefixes'],shape)]
   if len(prefix)!=9 or any(c not in ALPH[A]for s in prefix for c in s):continue
   sig=tuple(prefix)
   if sig in seen:continue
   seen.add(sig);real.append(dict(id=f'{origin}:{row.get("id",i)}',origin=origin,prefixes=prefix,eligible=all(len(p)==n for p,n in zip(prefix,shape))))
 p=locate(Path('results/form_templates_20261102/generated/MENU.json'));add('944',p,read(p)['alphabets'][str(A)])
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');p=locate(Path(idx[f'A{A}_real']['path']));add('980',p,[json.loads(s)for s in p.read_text().splitlines()])
 p=locate(Path(f'results/marathon72_1002_20261104/generated/menu_A{A}.json'));add('1002',p,read(p)['real'])
 arms=[a for a in read(ROOT/'results/finnish_natural_1004_20261104/FREEZE1004.json')['arms']if a['A']==A]
 for a in sorted(arms,key=lambda a:a['arm']):
  p=locate(Path(f'results/finnish_natural_1004_20261104/generated/menu_{a["arm"]}.json'));add('1004_'+a['arm'],p,read(p)['real'])
 decoys=[];rng=random.Random(1013050000+A);indices=list(range(len(real)));rng.shuffle(indices)
 for i in indices:
  source=real[i]
  if not source['eligible']:continue
  letters=list(ALPH[A][:-1]);shuffled=letters[:];rng.shuffle(shuffled);mapping=dict(zip(letters,shuffled));mapping[' ']=' '
  prefix=[''.join(mapping[c]for c in s)for s in source['prefixes']];sig=tuple(prefix)
  if sig in seen:continue
  seen.add(sig);decoys.append(dict(id='D1:'+source['id'],origin='D1',prefixes=prefix,eligible=True))
  if len(decoys)==200:break
 path=G/f'EYE_MENU_A{A}.json';write(path,dict(real=real,D1=decoys,shape=shape,pins=pins,order='944 then980 then1002 then1004 sorted arm; first distinct prefix tuple; D1 appended; shorter entries preserved but not authorized by a longer-crib gate.'))
 return dict(A=A,path=str(path),sha256=sha(path),real=len(real),eligible_real=sum(r['eligible']for r in real),uncalibrated=sum(not r['eligible']for r in real),D1=len(decoys),pins=pins)
