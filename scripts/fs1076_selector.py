from fs1076_solver import *
import numpy as np
ORDER=5
MASS=10.0
def train():
 clock('stage2_train_before');s=read(R/'SOURCES1076.json');training=s['allocation']['training'];seqs=[]
 for b in training:
  text=(G/f'books/A27_{b}.txt').read_text()[:250000];seqs.append(np.fromiter((ABC.index(c)for c in text),np.int32))
 table=G/'selector27.bin';counts=[];logs=[]
 for n in range(1,ORDER+1):
  cnt=np.zeros(27**n,np.int64)
  for seq in seqs:
   ix=np.zeros(len(seq)-n+1,np.int32)
   for j in range(n):ix=ix*27+seq[j:j+len(ix)]
   cnt+=np.bincount(ix,minlength=27**n)
  cnt=cnt.reshape((27,)*n)
  if n==1:prob=(cnt+.1)/(cnt.sum()+.1*27)
  else:prob=(cnt+MASS*np.expand_dims(prob,0))/(cnt.sum(axis=-1,keepdims=True)+MASS)
  logs.append(np.ascontiguousarray(np.log(prob).ravel(),dtype='<f8'));counts.append(dict(order=n,observations=int(cnt.sum()),types=int(np.count_nonzero(cnt))))
 with table.open('wb')as f:
  for z in logs:z.tofile(f)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(G/'score')],check=True)
 write(R/'SELECTOR1076.json',dict(status='FROZEN_BEFORE_FRESH_PLANTS',training_ids=training,used_ids=training,books=[dict(book=b,role='selector_training',normalized=pin(G/f'books/A27_{b}.txt'),maximum_training_characters=250000)for b in training],alphabet=ABC,order=ORDER,smoothing='Unigram add0.1; recursive suffix interpolation (count+10*P_lower)/(context_count+10).',mass=MASS,counts=counts,table=pin(table),scorer=pin(G/'score'),source=pin(Path(__file__)),native_source=pin(ROOT/'scripts/fs1076_score.cpp'),selection='Complete legal sets only. Sum natural log conditional character probabilities over each of nine independently reset bodies. Class score=max over all distinct first-character variants. Highest likelihood wins. Exact score ties: lexicographically smallest flattened plaintext rank sequence, then canonical [u,v,q,inverse].',A27_v3='Report only; never used to prune or rank.',success='Complete call, input facts pass, >=98% characters, both legal keys reencrypt every body exactly; unique exact plaintext requires exact. 3/4 and no readable null top choices. Capped calls unresolved and never ranked.',budget=pin(R/'ENUM_FREEZE1076.json')))
 clock('stage2_complete');checkpoint('freeze disjoint English five-gram language selector before plants')
def select(o,lengths=L):
 import sqlite3
 if o['status']not in ['COMPLETE','STRUCTURE_REJECTED']:return dict(status='UNRESOLVED',selected=None)
 if not o['classes']:return dict(status='EMPTY',selected=None)
 label=o['classes'].path.stem;inp=G/f'outputs/{label}.score_input.txt';scores=G/f'outputs/{label}.scores.txt';dbpath=G/f'outputs/{label}.sqlite';rankpath=G/f'outputs/{label}.ranks.jsonl'
 with inp.open('w')as f:
  f.write(str(len(lengths))+' '+' '.join(map(str,lengths))+'\n')
  for c in o['classes']:
   for v in c['variants']:f.write(c['core']+' '+v['first']+'\n')
 with inp.open()as f,scores.open('w')as g:
  subprocess.run([str(G/'score'),str(G/'selector27.bin'),'27',str(ORDER)],stdin=f,stdout=g,check=True)
 db=sqlite3.connect(dbpath);db.execute('PRAGMA temp_store=FILE');db.execute('PRAGMA cache_size=-4096');db.execute('CREATE TABLE ranks(score REAL,tie TEXT,ci INT,vi INT,corehash TEXT,rep TEXT)')
 with scores.open()as f:
  for ci,c in enumerate(o['classes']):
   best=None
   for vi,v in enumerate(c['variants']):
    val=float(next(f));pt=class_plain(c,v,lengths);tie=''.join(chr(97+x)for x in sum(pt,[]));z=(-val,tie,vi)
    if best is None or z<best:best=z
   negval,tie,vi=best;db.execute('INSERT INTO ranks VALUES(?,?,?,?,?,?)',(-negval,tie,ci,vi,digest(c['core']),canon(c['variants'][vi]['representative'])))
  assert not f.read().strip()
 db.commit();top=None;count=0
 with rankpath.open('w')as f:
  for val,tie,ci,vi,h,rep in db.execute('SELECT * FROM ranks ORDER BY score DESC,tie ASC'):
   count+=1;f.write(canon(dict(rank=count,class_index=ci,variant_index=vi,log_likelihood=val,core_sha256=h))+'\n')
   if top is None:top=dict(class_index=ci,variant_index=vi,log_likelihood=val,plaintext_sha256=digest([[ord(x)-97 for x in tie[sum(lengths[:i]):sum(lengths[:i+1])]]for i in range(len(lengths))]),core_sha256=h,solution=json.loads(rep))
 db.close()
 return dict(status='SELECTED',selected=top,ranks=pin(rankpath),class_count=count,scores=pin(scores))
if __name__=='__main__':train()
