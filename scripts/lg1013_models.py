import sys;sys.dont_write_bytecode=True
"""Extend977's frozen interpolation from4 to5, keeping training books fixed."""
from lg1013_common import *
def main():
 clock('stage1_models_begin');import numpy as np
 meta=read(ROOT/'results/fn_beam_977_20261103/MODELS.json');rows=[];books=[]
 for A in [27,30]:
  texts=[]
  for b in meta['books']:
   if b['A']!=A:continue
   p=LANE1/f'results/fn_beam_977_20261103/generated/books/A{A}_{b["book"]}.txt'
   assert sha(p)==b['normalized_sha256'];text=p.read_text();texts.append(np.fromiter((ALPH[A].index(c)for c in text),dtype=np.int64));books.append(dict(path=str(p),sha256=sha(p),book=b['book'],A=A))
  logs=[];prev=None
  for n in range(1,6):
   count=np.zeros(A**n,dtype=np.float64)
   for v in texts:
    code=np.zeros(len(v)-n+1,dtype=np.int64)
    for j in range(n):code=code*A+v[j:j+len(code)]
    count +=np.bincount(code,minlength=A**n)
   if n==1:prob=(count+.1)/(count.sum()+A*.1)
   else:
    mat=count.reshape(-1,A);prob=((mat+10*np.tile(prev.reshape(-1,A),(A,1)))/(mat.sum(axis=1)[:,None]+10)).ravel()
   assert np.allclose(prob.reshape(-1,A).sum(axis=1),1)
   logs.append(np.log(prob).astype('<f4'));prev=prob
  order4=np.concatenate(logs[:4]).tobytes();expected=next(m['sha256']for m in meta['models']if m['A']==A)
  assert hashlib.sha256(order4).hexdigest()==expected,'ORDER4_REGENERATION_MISMATCH'
  p=G/f'models/A{A}_order5.bin';np.concatenate(logs).tofile(p)
  rows.append(dict(A=A,order=5,path=str(p),sha256=sha(p),bytes=p.stat().st_size,regenerated_order4_sha256=expected))
 write(R/'MODELS1013.json',dict(models=rows,books=books,smoothing='977 unchanged: unigram add .1, higher orders Dirichlet total10 against suffix',extension='Only n=5 added; exact lower-order byte comparison passes. No test source trained.'))
 clock('stage1_models_complete')
if __name__=='__main__':main()
