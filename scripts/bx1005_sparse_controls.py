from bx1005_common import *
from bx1005_controls import signature,tied,verify,bridge_extra
def main():
 clock('sparse_controls_begin');out=[];chars=0;witnesses=0
 for i in range(4):
  p,unused=parse(G/f'inputs/control{i}_981.in');ref=[json.loads(s)for s in (G/f'outputs/control{i}_981.jsonl').read_text().splitlines()][:-1]
  pairs=[[0,2,1,3,3]];h=next(h for h in ref if tied(h,pairs));sp=[[0,1,h['text'][0][1]],[1,6,h['text'][1][6]]]
  expected=[h for h in ref if tied(h,pairs)and all(h['text'][b][j]==a for b,j,a in sp)]
  hs,s=call(f'sparse{i}_middle',p,G/'middle_sparse','-',extra=extra(0,2,3,pairs)+[len(sp),*[v for x in sp for v in x]])
  hb,sb=call(f'sparse{i}_bridge',p,G/'bridge','-',extra=bridge_extra(0,2,3,pairs,i%3,sp))
  assert s['exhaustive']and sb['exhaustive']and signature(hs)==signature(hb)==signature(expected)
  for rows in [hs,hb]:chars+=verify(rows,p,pairs=pairs);witnesses+=len(rows)
  out.append(dict(case=i,middle=len(hs),bridge=len(hb),expected=len(expected)))
 write(R/'SPARSE_CONTROLS1005.json',dict(passed=True,rows=out,physical_witnesses=witnesses,physical_characters=chars,middle_change='Only serialized sparse class-letter givens; all1003search/transitions retained.'))
 clock('sparse_controls_complete')
if __name__=='__main__':main()
