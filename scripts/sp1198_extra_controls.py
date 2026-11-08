"""Fresh exact controls for the class and chunk scheduling additions."""
from sp1198_controls import *
def main():
 clock('extra_controls_start');rows=[]
 for i in range(12):
  seed=1198102000+i;m=tiny(seed);m['reset']=5;rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];p=[rng.randrange(3) for _ in range(3)];pt=[p+[rng.randrange(3) for _ in range(n-3)] for n in (9,10,11)];ct=encode(m,pt,sig,h);want=expected(m,ct,3)
  for mode in (0,1,2):
   spec=dict(model=m,ct=ct,depth=3,enumerate=True,B=8,mode=mode,words=[[0,1],[1,2],[2,0]])
   on=treecall(spec,15,f'extra{i}_m{mode}_on');off=treecall(spec|dict(sharing=False),15,f'extra{i}_m{mode}_off');assert on['status']==off['status']=='COMPLETE';assert sets(on)==sets(off)==want,(i,mode,sets(on),want)
   rev=None
   if i<2:
    rev=treecall(spec|dict(reverse=True),15,f'extra{i}_m{mode}_rev');assert sets(rev)==want
   rows.append(dict(case=i,mode=mode,keys=sum(map(len,want.values())),on=on['seal'],off=off['seal'],reverse=rev['seal'] if rev else None))
 write(R/'MODE_CONTROLS1198.json',dict(status='PASS',fresh_puzzles=12,mode_pairs=36,reverse=6,rows=rows));clock('extra_controls_complete');checkpoint('stage1 all three schedules exact fresh reduced keysets with sharing on off and reversed children')
if __name__=='__main__':main()
