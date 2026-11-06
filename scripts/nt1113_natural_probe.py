"""Pre-plant exact continuous-opening feasibility check, never a naming search."""
from nt1113_sources import *
def run():
 clock('natural_opening_feasibility_before');members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');rows=[]
 for case,b in enumerate(PILOT_BOOKS):
  family=['CREVASSE_LADDER','MATRIX_EJECT'][case//2];seed=1113200000+case;m=random.Random(seed).choice([q for q in members if q['family']==family]);s=(G/f'books/A27_{b}.txt').read_text();groups=repeated(s,24);tested=0;matches=[];best=0;bestpos=None
  for prefix,ps in groups.items():
   if len({s[p+24]for p in ps})<3:continue
   cache={p:encrypt(m,[[ABC.index(c)for c in s[p:p+49]]],list(range(83)))[0]for p in ps}
   for i,j in itertools.combinations(ps,2):
    if s[i+24]==s[j+24]:continue
    tested+=1;a=cache[i];v=cache[j];mask=[c==d for c,d in zip(a,v)];score=sum(c==d for c,d in zip(mask,MASK));
    if score>best:best=score;bestpos=[i,j]
    if mask==MASK:matches.append([i,j])
  row=dict(case=case,book=b,member=m['name'],pairs_tested=tested,exact_mask_pairs=len(matches),matches=matches,best_mask49_cells=best,best_offsets=bestpos)
  rows.append(row);print('EXACT NATURAL OPENINGS',row,flush=True)
 write(G/'natural_feasibility.json',rows)
if __name__=='__main__':run()
