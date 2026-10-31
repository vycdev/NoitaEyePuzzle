print('TRANSFER763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
def compute():
 folder=G/'main'if(G/'main/packets.jsonl').exists()else G/'pilot';cols=collections.defaultdict(list)
 for q in stream(folder/'packets.jsonl'):
  if q['control']or q['id']not in ('K0','K0_BRANCH','R_6_3'):continue
  v=[dict(ties=0,tie_hits=0,unequal=0,unequal_hits=0)for _ in (0,1)]
  for i,j,f in S.TREE:
   d=v[int(BLOCK[i]!=BLOCK[j])]
   for lag in range(1,5):
    c=f+lag;tie=q['pt'][i][c]==q['pt'][j][c];hit=q['S'][i][c]==q['S'][j][c];d['ties'if tie else'unequal']+=1;d['tie_hits'if tie else'unequal_hits']+=hit
  assert sum(x['tie_hits']+x['unequal_hits']for x in v)==R.returns(q['S'])['bins'][0]
  cols[q['id']].append(v)
 out={}
 for arm,vs in cols.items():
  groups=[]
  for k in (0,1):
   sums={f:sum(v[k][f]for v in vs)for f in vs[0][k]};sums.update(tie_return_rate=sums['tie_hits']/sums['ties']if sums['ties']else None,unequal_return_rate=sums['unequal_hits']/sums['unequal']if sums['unequal']else None,per_packet_tie_rate=D.describe([v[k]['tie_hits']/v[k]['ties']for v in vs if v[k]['ties']]),per_packet_unequal_rate=D.describe([v[k]['unequal_hits']/v[k]['unequal']for v in vs if v[k]['unequal']]));groups.append(sums)
  out[arm]=dict(n=len(vs),same_branch=groups[0],cross_branch=groups[1])
 return dict(status='LATE_DESCRIPTIVE',stage=folder.name,arms=out,definition='All raw body-pair bin1 opportunities, same fork and card convention. Quotients are descriptive clustered fractions, not independent Bernoulli observations. Per-packet median95 intervals use exact order statistics.')
if __name__=='__main__':
 clock('raw_transfer_start',delivery=True);native();z=compute();save('RAW_BIN1_TRANSFER.json',z);out=G/'transfer_empty';out.mkdir(exist_ok=True);again=compute();assert canon(z)==canon(again);save('RAW_BIN1_TRANSFER.json',again,out);save('RAW_TRANSFER_REBUILD.json',dict(status='PASS',hash=digest(z)));clock('raw_transfer_complete',delivery=True)
