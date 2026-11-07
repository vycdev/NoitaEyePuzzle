from bk1184_common import *
from bk1184_controls import tiny,brute
def main():
 rows=[]
 for kind in (0,1):
  for i in range(6):
   seed=1184001000+100*kind+i;m=tiny(kind,seed);rng=random.Random(seed);ct=[[rng.randrange(5) for _ in range(n)] for n in (4,5,6)];expected=next((h for h in range(1,16) if not brute(m,prefix(ct,h))),None)
   rows.append(dict(kind=kind,case=i,exact_first_death=expected,full_SAT_rightcensored=expected is None,spec=dict(model=m,ct=ct,lookahead=read(R/'LOOKAHEAD_FREEZE1184.json')['L'],first_death=True)))
 write(sys.argv[1],dict(rows=rows))
if __name__=='__main__':main()
