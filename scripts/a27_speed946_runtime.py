"""Regenerate pinned public bytes and native libraries only in946 generated storage."""
from a27_speed946_common import *
def ensure(cfg):
 from a27_speed946_books import provision
 import numpy as np
 expected=read(R/'MODEL_PINS.json')
 # Public normalized T bytes and exact902 four-gram formula; no recalibration.
 if any(not(G/'books'/f'text{bid}.txt').exists()for bid in [11,84]):provision([11,84],{str(x['book']):x for x in read(ROOT/'results/small_key_gate_20261102/BOOKS.json')['rows']if x['book']in[11,84]},record=False)
 texts=[(G/'books'/f'text{bid}.txt').read_text()for bid in [11,84]]
 for bid in [11,84]:assert sha(G/'books'/f'text{bid}.txt')==expected[f'text{bid}.txt']
 lp=G/'books/lm27.npy';lex=G/'books/lex27.json'
 if not lp.exists():
  seqs=[np.fromiter(map({c:i for i,c in enumerate(alphabet(27))}.get,t),np.int32)for t in texts];counts=[];A=27
  for n in range(1,5):
   total=np.zeros(A**n,np.int64)
   for s in seqs:
    ix=np.zeros(len(s)-n+1,np.int64)
    for j in range(n):ix=ix*A+s[j:j+len(ix)]
    total+=np.bincount(ix,minlength=A**n)
   counts.append(total.reshape((A,)*n))
  p=(counts[0]+.1)/(counts[0].sum()+.1*A)
  for n in range(2,5):p=(counts[n-1]+10*np.expand_dims(p,0))/(counts[n-1].sum(axis=-1,keepdims=True)+10)
  np.save(lp,np.ascontiguousarray(np.log(p).ravel()))
 if not lex.exists():write(lex,sorted(set(w for t in texts for w in t.split())))
 for n in ['lm27.npy','lex27.json']:assert sha(G/'books'/n)==expected[n],('T_MODEL_CHANGED',n)
 for name in ['OPENINGS.json','CALIBRATION.json']:
  target=G/name
  if not target.exists():target.write_bytes((R/name).read_bytes())
  assert sha(target)==expected[name]
 for stem in ['engine','source759']:
  source=ROOT/f'scripts/a27_speed946_{stem}.cpp';target=G/f'{stem}.dylib';pin=G/f'{stem}_BUILD.json';sh=sha(source)
  if not(target.exists()and pin.exists()and read(pin).get('source')==sh and read(pin).get('binary')==sha(target)):
   subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(source),'-o',str(target)],check=True);write(pin,dict(source=sh,binary=sha(target)))
 records=read(R/'BOOKS.json');selected=cfg['books'];provision(selected,{str(b):records[str(b)]for b in selected},record=False)
 for b in selected:assert sha(G/'books'/f'text{b}.txt')==cfg['book_hashes'][str(b)]
