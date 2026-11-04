"""Post-seal physical-card certificates for leading-symbol puzzle ambiguity.

No grade, model, budget, menu or solver is changed; no Eye values are accessed.
"""
import sys;sys.dont_write_bytecode=True
from jb1008_common import *
from tol1001_physical import physical_key,encrypt
from jb1008_recount import parse_input,pcost

def main():
 clock('stage7_leading_equivalence_before');rows=[]
 for A in[27,30]:
  letters=0;images=0
  for x in range(A):
   for k in range(A):
    readers,initial,moves=physical_key('M61_A4',[x,k,0,0],list(range(83)),A)
    expected=(2*((-x)%A)-1)%83
    assert (expected==82)==(x==0)
    for a in range(A):
     target=82 if(a+k)%A==0 else expected
     assert moves[a][readers[a]]==target
     letters+=1;images+=len(moves[a])
  rows.append(dict(A=A,keywords=A*A,reader_images_checked=letters,physical_action_cells_constructed=images,all_normal_letters_share_postread_site=True,exception_joins_exactly_when_x_zero=True))
 pairs=[(27,'PILOT_e2',1,''),(27,'LAD_A27_L188_e1',0,''),(27,'LAD_A27_L188_e1',2,'_report300')];proofs=[]
 for A,tag,i,suffix in pairs:
  ap=G/'answers'/f'{tag}_{i}.json'
  if not ap.exists():continue
  ans=read(ap);d=parse_input(G/'inputs'/(tag+'_p'+str(i)+suffix+'.in'));word=ans['w'];pt=ans['text'];ct=encrypt('M61_A4',word,ans['q'],pt,A);rs,h,moves=physical_key('M61_A4',word,ans['q'],A);a=pt[0][0]
  assert all(b[0]==a for b in pt);post=moves[a][rs[a]]
  # chart maps engine q sites to physical initial positions.
  _,chart,_=physical_key('M61_A4',word,list(range(83)),A);inverse_chart=[chart.index(p)for p in range(83)]
  checked=0;different=0
  for beta in range(A):
   if moves[beta][rs[beta]]!=post:continue
   inverse_move=[moves[beta].index(p)for p in range(83)]
   physical=[inverse_move[moves[a][p]]for p in h];q=[inverse_chart[p]for p in physical];trial=[row[:]for row in pt]
   for row in trial:row[0]=beta
   assert sorted(q)==list(range(83))and encrypt('M61_A4',word,q,trial,A)==ct
   assert all(sum(pcost(x,y,A,d['orth'])for x,y in zip(c,t))<=d['e']for c,t in zip(d['crib'],trial))
   assert sum(x!=y for u,v in zip(pt,trial)for x,y in zip(u,v))==(0 if beta==a else 9)
   checked+=1;different+=beta!=a
  proofs.append(dict(call=tag+'_p'+str(i)+suffix,A=A,w=word,leading_choices_checked=checked,nine_character_alternatives=different,all_full_messages_reencrypted=True,within_frozen_per_path_budget=True,characters_per_alternative=1027))
 write(R/'LEADING_EQUIVALENCE_CONTROLS1008.json',dict(posthoc_diagnostic_only=True,grades_unchanged=True,action_reader_checks=rows,full_message_certificates=proofs,eye_values_read=False));clock('stage7_leading_equivalence_checkpoint',reader_images=sum(x['reader_images_checked']for x in rows),full_message_alternatives=sum(x['leading_choices_checked']for x in proofs))
if __name__=='__main__':main()
