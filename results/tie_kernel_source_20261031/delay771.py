print('771_DELAY_THEORY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common771 import *
def run():
 clock('late_delay_theory_before')
 theorem='For R63 with delay3, a common reset/prefix, one differing letter at f, and equal letters through tested clock t=f+1,f+2,f+3: decks remain identical until the update after f+3, but the pending-reader shifts differ by a_f-b_f, nonzero modulo41 for A<=30. Distinct sites in a permutation deck cannot emit the same label. Therefore the tied return probability is exactly0 at each of these three clocks, for every legal saved key. At f+4 the pending readers resynchronize and the first differing action has been applied; no zero rule persists.'
 save('R63_DELAY_PRECOUNT.json',dict(role='LATE_DESCRIPTIVE',theorem=theorem,predicted_tied_returns_lag1_2_3=0,saved_packets_only=True,new_source_dials=0,why_late='Numeric delay specialization added after the frozen frontier; it has no verdict or source-selection role.'))
 counts=collections.defaultdict(lambda:collections.Counter());seen=collections.Counter()
 for origin,path in [('763',ROOT/'results/branch_key_card_20261031/generated/main/packets.jsonl'),('767',OLD/'generated/frontier/packets.jsonl')]:
  for q in stream(path):
   if q.get('control'):continue
   m=q.get('machine',q['id'].split('__')[-1])
   if m not in ['K0','R_6_3']:continue
   if origin=='763'and seen[m]>=1024:continue
   seen[m]+=origin=='763'
   law=q['id'].split('__')[0]if'__'in q['id']else'W2';key=origin+'/'+m+'/'+law
   if m=='R_6_3':assert q['key']['kind']=='RAIL'and q['key']['d']==3 and len(q['key']['read'])<=30
   for i,j,f in S.TREE:
    d=0
    for t in range(f,min(f+65,L[i],L[j])):
     lag=t-f
     if lag>=1 and d==1 and q['pt'][i][t]==q['pt'][j][t]:
      g=str(lag)if lag<=8 else'9+';counts[key][g+'/n']+=1;counts[key][g+'/k']+=q['S'][i][t]==q['S'][j][t]
     d+=q['pt'][i][t]!=q['pt'][j][t]
   if origin=='763'and seen['K0']>=1024 and seen['R_6_3']>=1024:break
 groups={}
 for key,c in sorted(counts.items()):
  g={x:dict(n=c[x+'/n'],returns=c[x+'/k'],rate=c[x+'/k']/c[x+'/n']if c[x+'/n']else None,exact95=D.interval(c[x+'/k'],c[x+'/n'])if c[x+'/n']else None)for x in [str(i)for i in range(1,9)]+['9+']}
  if'/R_6_3/'in key:assert all(g[str(x)]['returns']==0 for x in [1,2,3])
  groups[key]=g
 save('R63_DELAY_THEORY.json',dict(status='LATE_DESCRIPTIVE',theorem=theorem,groups=groups,all_R63_lag1_2_3_tied_returns_zero=True,hold_zero_source_tested=False,hold_zero_scope='The frozen eight-setting TILE menu starts at h1, not h0. A protected first-fork letter can serve as an unequal separator for a future h0 window, but no extra source setting or cipher trial is added here.',implication='d alone mixes pending-reader and synchronized-reader regimes. This explains why a d-only law cannot specify R63 returns; it is not a new machine, key law, or Eye claim.'))
 clock('late_delay_theory_checkpoint')
