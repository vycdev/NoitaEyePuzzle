from common750 import *
from analysis750 import transfer_excess

def pairruns(S,i,j):
 f=fork(i,j);out=[];start=None
 for t in range(f+1,min(L[i],L[j],f+65)+1):
  hit=t<min(L[i],L[j],f+65) and S[i][t]==S[j][t]
  if hit and start is None:start=t
  if not hit and start is not None:out.append([start,t,t-start]);start=None
 return out

def main():
 clock('late_descriptive_before');save('PAIR13_EXPECTED.json',dict(status='EXPECTED_FIRST',pair='E1W1',fixture_first49_mask='1^24 0^4 1^4 0^4 1^13',runs=[[28,32,4],[36,49,13]],count13=1))
 S=[[10000*i+t for t in range(n)] for i,n in enumerate(L)]
 for t in [*range(24),*range(28,32),*range(36,49)]:S[1][t]=S[0][t]
 assert pairruns(S,0,1)==[[28,32,4],[36,49,13]]
 out={};paired={}
 for stage in ('screen','pilot','main','frame_report'):
  if not (G/stage/'packets.jsonl').exists():continue
  rows=[{k:r[k] for k in ('trial','id','machine','w','control','language','book','site83')} for r in stream(G/stage/'rows.jsonl')];paired[stage]={lang:transfer_excess([r for r in rows if lang=='all' or r['language']==lang]) for lang in ('all','en','fi')};by=collections.defaultdict(list)
  z={}
  for p in stream(G/stage/'packets.jsonl'):
   runs=pairruns(p['S'],0,1);count=sum(h[2]>=13 for h in runs);exact=all((p['S'][0][t]==p['S'][1][t])==(t<24 or 28<=t<32 or 36<=t<49) for t in range(49))
   for lang in ('all',p['language']):
    k=p['id']+'/'+lang;v=z.setdefault(k,dict(n=0,w=p['w'],machine=p['machine'],control=p['control'],exact_first49_mask=0,E1W1_13run_blocks=0,E1W1_13run_count=0,estimator='NONE: plain counts only; no new13-run test or evidence rule'))
    v['n']+=1;v['exact_first49_mask']+=exact;v['E1W1_13run_blocks']+=count>0;v['E1W1_13run_count']+=count
  out[stage]=z
 save('PAIR13_COUNTS.json',dict(status='LATE_DESCRIPTIVE',stages=out));save('TRANSFER_EXCESS_BY_LANGUAGE.json',dict(status='LATE_DESCRIPTIVE',stages=paired));clock('late_descriptive_checkpoint')
if __name__=='__main__':main()
