from run732 import *

def saved_choice_forecasts():
 counts={n:dict(A=0,B2=0,attempted=0,B2_unscored=0) for n in (9,7)}
 for root,n,r in saved_refs():
  c=counts[n];c['attempted']+=1
  if not r.get('complete',True):continue
  stem=r['stem'];pkt=json.loads((root/f'generated/solver/{stem}.input.json').read_text());ans=json.loads((root/f'generated/evaluator/{stem}.answer.json').read_text());rows=json.loads((root/f'generated/solver/{stem}.output.json').read_text())['rows'];truth=canon(x for b in ans['plaintext'] for x in b);L=len(truth)
  idx=top_set(rows)[0];c['A']+=50*align(truth,rows[idx]['plaintext'],3)[0]<=L
  if len(top_set(rows))==1:
   # All mass outside the A top is not assumed absent; B2 may be unscored on
   # these saved rows. Report the policy 'A singleton, B2 inside tied top'.
   c['B2']+=50*align(truth,rows[idx]['plaintext'],3)[0]<=L
  else:
   chosen=min(top_set(rows),key=lambda i:(-(rows[i]['B2_log2'] if rows[i].get('B2_log2') is not None else -math.inf),rows[i]['plaintext']))
   assert rows[chosen].get('B2_log2') is not None
   c['B2']+=50*align(truth,rows[chosen]['plaintext'],3)[0]<=L
 save('SAVED_POLICY_FORECASTS.json',dict(status='DESCRIPTIVE_SAVED_ONLY',rows={str(n):dict(lexical_A=forecast(c['A'],c['attempted']),A_singleton_B2_within_top=forecast(c['B2'],c['attempted'])) for n,c in counts.items()},qualification='Supplemental named policies on exposed saved rows. GATE_SAFE remains worst A-top. No new B2 wins, no rung or authorization; optional stopping means binomial intervals are reference intervals.'))

def exact_finite_condition():
 # Counterexample to treating coalescence as necessary for a finite text.
 S=list(range(5));R=[0,1,2];ps=[[[0,3]],[[1,4]],[[2,3]]];us=[]
 for pairs in ps:u=S.copy();x,y=pairs[0];u[x],u[y]=u[y],u[x];us.append(u)
 key=dict(n=5,a=3,m=1,read=R,F=R,S=S,actions=us,pairs=ps,deck=S)
 plant=[[0,2],[0,1]];rival=[[1,2],[1,1]];other={**key,'deck':[3,0,2,4,1]};ct=physical(key,plant);assert physical(other,rival)==ct
 assert us[0].index(R[0])!=us[1].index(R[1])
 save('FINITE_ROOT_CONDITION.json',dict(status='PROVED',exact_condition='For fixed readers/actions and proposed finite text, form every queried site s_t=(U_p0 composed ... composed U_p(t-1))(r_pt). A free deck exists iff s_i=s_j exactly when c_i=c_j over all cells. The consistent injective partial site->cipher-label map then completes to a permutation. This is necessary and sufficient; no-double and TC legality are independent deck properties.',universal_absorption='inverse(Ua)(ra)=inverse(Ub)(rb) is necessary and sufficient for changing only the first token and the initial deck while coalescing the entire deck after its update. It is sufficient but not necessary for finite-ciphertext rivals; it does not characterize arbitrary changes to other key components.',finite_counterexample=dict(key=key,planted=plant,rival_key=other,rival=rival,ciphertext=ct,predicate=False,physical=True),comparison='All108 saved rivals satisfy the stronger universal absorption predicate using their planted actions/readers, as already checked in STAGE1. The broader finite condition adds no saved unmatched case.',checkpoint=clock('finite_condition_supplement')))

if __name__=='__main__':saved_choice_forecasts();exact_finite_condition()
