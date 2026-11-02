"""Rebuild ignored dependencies from frozen plans, committed C++, public books."""
from common884 import *
import numpy as np
original_G=G
if len(sys.argv)>1:
 G=Path(sys.argv[1]).resolve();assert G.is_relative_to(original_G),'Validation destination must stay under this task generated/.'
os.environ['TMPDIR']=str(G/'tmp')
for p in (G,G/'tmp',G/'cache'):p.mkdir(parents=True,exist_ok=True)
assert not any(p.is_file()or p.is_symlink()for p in G.rglob('*')),'Use a fresh empty generated directory; never overwrite archived outputs or dependency symlinks.'
books=read(ROOT/'results/eye_map_source_20261030/generated/books.json')
plans=read(D/'SOURCE_PLANS.json');write(G/'source_plan.json',plans['SB3L'])
for m in read(D/'SOURCE_MODELS.json'):
 b=next(b for b in books if b['book']==m['book']and b['language']==m['language']);A=m['A'];lookup={c:i for i,c in enumerate(b['alphabet'])};seq=np.fromiter((lookup[c]for c in b['text']),np.int32);cts=[]
 for n in range(1,5):
  z=np.zeros(len(seq)-n+1,np.int64)
  for j in range(n):z=z*A+seq[j:j+len(z)]
  cts.append(np.bincount(z,minlength=A**n).reshape((A,)*n))
 p=(cts[0]+.1)/(len(seq)+.1*A)
 for n in range(2,5):p=(cts[n-1]+10*np.expand_dims(p,0))/(cts[n-1].sum(axis=-1,keepdims=True)+10)
 logp=np.ascontiguousarray(np.log(p).ravel());assert digest(logp.tolist())==m['hash'];np.save(G/f'model_{m["index"]}.npy',logp)
import re
paths=[ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt',ROOT/'data/reference_texts/kalevala_english_pg5186.txt']
words=sorted(set(w.lower()for p in paths for w in re.findall(r'[a-zA-ZäöåÄÖÅ]+',p.read_text())));assert len(words)==read(D/'WORDLIST.json')['n'];write(G/'words.json',words)
builds=[('source_sampler867.dylib',ROOT/'results/arc_solver_ladder_20261102/source_sampler867.cpp'),('core759.dylib',ROOT/'results/map_corner_redteam_20261031/core759.cpp'),('closures870.dylib',ROOT/'results/k0_arc_bridge_20261102/codec870.cpp'),('cycles884.dylib',D/'cycles884.cpp'),('native876.dylib',ROOT/'results/marathon51_20261102/detector876.cpp'),('native884.dylib',D/'native884.cpp')]
for name,src in builds:subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(src),'-o',str(G/name)],check=True)
subprocess.run(['clang++','-std=c++17','-O3',str(D/'LU.cpp'),'-o',str(G/'LU')],check=True)
write(D/'BOOTSTRAP_REPLAY.json',dict(passed=True,models=12,words=len(words),builds=[name for name,_ in builds]+['LU'],no_other_clone_write=True))
