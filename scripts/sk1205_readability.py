"""Pinned A27v3 readability, report-only; no new training or thresholds."""
from sk1205_common import *
from sk1205_assets import prior
import numpy as np,urllib.request
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())

def prepare():
 old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json');sources=[]
 for row in old['training']:
  bid=row['book'];expect=row['pin']['sha256'];dst=G/f'books/TRAIN{bid}.txt';candidates=[row['pin']['path']]+[f'generated/{task}/books/TRAIN{bid}.txt'for task in('rg1199','m6e1202','hv1201','mg1189','cd1186','nf1192','pp1191','cb1183')];src=next((p for path in candidates if(p:=prior(path,expect))is not None),None)
  if src:shutil.copyfile(src,dst)
  elif not dst.exists():
   raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=45).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);dst.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():z.start()].lower()).split()))
  assert pin(dst)['sha256']==expect;sources.append(pin(dst))
 model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
 text=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i])for i in range(9)];pt=[[ABC.index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(off,L)];a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'READABILITY1205.json',dict(status='PASS',rule_sha256=RULE,table=pin(G/'lm27.npy'),training=sources,control=a,independent=b,report_only=True,code=[pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'scripts/m74g_1014_v3.py')]))

def score(pt,A=27):
 if _MODEL is None:prepare()
 if A==30:
  abc='abcdefghijklmnopqrstuvwxyzåäö ';pt=[[ABC.index(v)for v in unicodedata.normalize('NFKD',''.join(abc[a]for a in row)).encode('ascii','ignore').decode()]for row in pt]
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':prepare()
