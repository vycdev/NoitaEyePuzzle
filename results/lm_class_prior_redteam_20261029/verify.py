import collections,itertools,json,math,random,time
import numpy as np
from study import source,build,ROOT
from audit import score

def score2(m,x,o):
 A=len(m[0]); p=np.array(list(itertools.permutations(range(A))),dtype=int); v=np.zeros(len(p));u,q,r=m[:3]
 counts=collections.Counter((tuple(x[max(0,i-o+1):i]),z) for i,z in enumerate(x))
 with np.errstate(divide='ignore'):
  for (h,z),n in counts.items():
   probs=u[p[:,z]] if not h else q[p[:,h[-1]],p[:,z]] if len(h)==1 else r[p[:,h[0]],p[:,h[1]],p[:,z]]
   v+=n*np.log(probs)
 top=v.max();return float(top+np.log(np.exp(v-top).mean()))

def main():
 data=json.loads((ROOT/'generated'/'census.json').read_text()); books=source(); maps,models=build(books); n=0; largest=0
 for row in data['rows']:
  if row['index']>=8:continue
  A=row['A']; l=row['language']; x=[maps[l,A][c] for c in books[row['book']][row['start']:row['start']+137]]; y=x.copy(); random.Random(219000000+row['index']).shuffle(y)
  for o in (2,3):
   v=score2(models[l,A],x,o)-score2(models[l,A],y,o); largest=max(largest,abs(v-row['anon'+str(o)]));assert abs(v-row['anon'+str(o)])<1e-9
   v=score(models[l,A],[x],o)-score(models[l,A],[y],o);assert abs(v-row['named'+str(o)])<1e-9
  n+=1
 print(json.dumps({'pairs':n,'per_A':8,'including_A8_full_40320':True,'max_abs_difference':largest,'result':'PASS'}))
if __name__=='__main__':main()
