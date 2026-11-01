print('788_TIED_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables788 import *
def run():
 raw={lang:read(D/f'TIED_BIN4_PART{slot}.json')for slot,lang in [(0,'en'),(1,'fi')]};out={}
 for a in raw['en']['cells']:
  for lang in ['en','fi','all']:
   c=Counter()
   for l in (['en','fi']if lang=='all'else[lang]):c.update(raw[l]['cells'][a])
   bins={}
   for k,n in c.items():
    scope,d,tie,what=k.split('/')
    if what!='opportunities':continue
    hits=c.get(f'{scope}/{d}/{tie}/returns',0);bins[f'{scope}/{d}/{tie}']=dict(returns=hits,opportunities=n,observed_fraction=hits/n if n else None,exact_binomial95=interval(hits,n),qualification='Exact binomial interval descriptive only: multiple within-block opportunities are dependent; no independent-opportunity population calibration is claimed.')
   out[a+'/'+lang]=dict(blocks=256 if lang=='all'else 128,bins=bins)
 write(D/'TIED_RETURN_TABLES.json',dict(groups=out,total_difference_and_recent8=True,bin4_lags='17–32',weight=0))
if __name__=='__main__':run()
