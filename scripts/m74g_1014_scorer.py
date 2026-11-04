"""Byte-preserved A27v3 equations with owned T-only model storage."""
from m74g_1014_common import *
import importlib.util,shutil
ABC=ALPH[27]
def prepare():
 old=ROOT/'results/small_key_gate_20261102';pins=read(old/'BOOKS.json');copied=[]
 for bid in [11,84]:
  row=next(r for r in pins['rows']if r['book']==bid);src=old/f'generated/text{bid}.txt';dest=G/'books'/f'text{bid}.txt'
  if src.exists():shutil.copyfile(src,dest)
  else:
   from m74g_1014_sources import fetch,strip
   raw=fetch(bid).read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);dest.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():b.start()].lower()).split()))
  assert sha(dest)==row['normalized_sha256'];copied.append(dict(book=bid,sha256=sha(dest)))
 spec=importlib.util.spec_from_file_location('v3_owned',ROOT/'scripts/m74g_1014_v3.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 text=(G/'books/text11.txt').read_text();pt=[[ABC.index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(OFF,L)]
 f=mod.features(pt);i=mod.independent_features(pt)
 for k in f:
  if type(f[k])in [int,float]:assert abs(f[k]-i[k])<1e-7,(k,f[k],i[k])
  else:assert f[k]==i[k]
 write(R/'SCORER1014.json',dict(passed=True,sources=copied,equations=sha(ROOT/'scripts/m61_legacy_readability.py'),owned_equations=sha(ROOT/'scripts/m74g_1014_v3.py'),rules=sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md'),lm_sha256=sha(G/'lm27.npy'),control=f,independent=i,A30='transliterated A27v3 report-only; literal Finnish text also exported'))
 return mod
if __name__=='__main__':prepare()
