"""Split/restart exact tiny census with serialized frontier and learned facts."""
from sp1198_controls import *
def main():
 rows=[]
 for i in range(4):
  seed=1198105000+i;m=tiny(seed);m['reset']=5;rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];p=[rng.randrange(3) for _ in range(3)];pt=[p+[rng.randrange(3) for _ in range(n-3)] for n in (9,10,11)];ct=encode(m,pt,sig,h);want=expected(m,ct,3);spec=dict(model=m,ct=ct,depth=3,enumerate=True,B=8)
  first=treecall(spec|dict(stop_nodes=5),15,f'resume{i}_first');assert first['status']=='CAPPED'
  second=treecall(spec|dict(start_depth=first['completed_depth'],cursor=first['cursor'],frontier=first['frontier'],pending=first['pending'],nogoods=first['nogoods']),15,f'resume{i}_second');got=sets(first)
  for p,ks in sets(second).items():got.setdefault(p,set()).update(ks)
  assert second['status']=='COMPLETE' and got==want,(i,first,second,want)
  rows.append(dict(case=i,first=first['seal'],second=second['seal'],exact_keysets_equal=True))
 write(R/'RESUME_CONTROLS1198.json',dict(status='PASS',cases=4,rows=rows));checkpoint('stage1 serialized frontier and nogood continuation exact split-run controls')
if __name__=='__main__':main()
