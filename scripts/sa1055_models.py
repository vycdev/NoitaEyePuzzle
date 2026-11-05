"""Rebuild the absent 977 order-four table from its pinned public corpus law."""
from sa1055_common import *
import urllib.request

def main():
 t=time.monotonic();clock('models_before');import numpy as np
 old=read(ROOT/'results/fn_beam_977_20261103/MODELS.json');counts=[None]+[np.zeros(27**n,dtype=np.float64)for n in range(1,5)];books=[]
 for bid in [2956,4300]:
  p=G/f'models/pg{bid}.txt';p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=30).read());raw=p.read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);body=raw[lo.end():hi.start()];txt=''.join(c for c in body.lower()if c in ABC[27]);v=np.fromiter((ABC[27].index(c)for c in txt),dtype=np.int64)
  for n in range(1,5):
   code=np.zeros(len(v)-n+1,dtype=np.int64)
   for j in range(n):code=code*27+v[j:j+len(code)]
   counts[n]+=np.bincount(code,minlength=27**n)
  books.append(dict(book=bid,raw=pin(p),characters=len(txt),normalized_sha256=hashlib.sha256(txt.encode()).hexdigest()))
 probs=[None,(counts[1]+.1)/(counts[1].sum()+27*.1)]
 for n in range(2,5):
  mat=counts[n].reshape(-1,27);back=np.tile(probs[n-1].reshape(-1,27),(27,1));probs.append(((mat+10*back)/(mat.sum(axis=1)[:,None]+10)).ravel())
 p=G/'models/A27_order4.bin';np.concatenate([np.log(probs[n]).astype('<f4')for n in range(1,5)]).tofile(p);expected=next(m['sha256']for m in old['models']if m['A']==27);assert sha(p)==expected,(sha(p),expected)
 prior=L3/'results/grow_prior_1040_20261105/generated/models/A27_prior_v2.bin';meta=read(ROOT/'results/grow_prior_1040_20261105/PRIORS1040.json');expected_prior=next(m['model']['sha256']for m in meta['models']if m['A']==27);assert sha(prior)==expected_prior
 write(R/'MODELS1055.json',dict(status='PASS',used_table=pin(p),expected977_hash=expected,rebuild_books=books,whole_text_model='977 order4; contexts reset at each body; all9bodies scored, openings counted per body',pinned1040_English_prior=pin(prior),prior1040_use='authenticated only; no new prior selection or training',order5_reference=read(R/'PINS1055.json')['models']))
 charge('models',time.monotonic()-t);clock('models_complete')
if __name__=='__main__':main()
