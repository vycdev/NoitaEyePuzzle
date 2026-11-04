import sys;sys.dont_write_bytecode=True
"""Post-seal independent truth-path ranking diagnosis, never a search controller."""
from lg1013_common import *
import array
from lg1013_actions import pull,readers

def main():
 clock('stage6_global_anatomy_begin');assert(R/'PILOT_OUTPUT_SEAL1013.json').exists();detail=[];compact=[]
 for i in range(4):
  ans=read(G/f'answers/pilot{i}.json');p=read(G/f'inputs/pilot_packet{i}.json');A=p['a'];N=83;ct=p['ct'];crib=p['cr'];word=tuple(ans['keyword']);rs=readers(A);q=[-1]*N;owner=[-1]*N
  model=array.array('f');model.frombytes((G/f'models/A{A}_order5.bin').read_bytes());offs=[0]+[sum(A**k for k in range(1,n))for n in range(1,6)]
  def lp(hist,a):
   z=hist[-4:]+[a];ix=0
   for c in z:ix=ix*A+c
   return model[offs[len(z)]+ix]
  def bind(label,site):
   assert q[label]<0 or q[label]==site
   assert owner[site]<0 or owner[site]==label
   q[label]=site;owner[site]=label;assert q[label]==ans['q'][label]
  decks=[list(range(N))for _ in ct];hist=[[]for _ in ct];pos=[0]*len(ct)
  def advance(b,a):hist[b].append(a);pos[b]+=1;decks[b]=[decks[b][z]for z in pull('M61_A4',word,a,A)]
  def child_survives(b,lab,candidate):
   qc=q[:];oc=owner[:];dc=[d[:]for d in decks];ps=pos[:];qc[lab]=candidate['site'];oc[candidate['site']]=lab
   letter=candidate['letter'];dc[b]=[dc[b][z]for z in pull('M61_A4',word,letter,A)];ps[b]+=1
   changed=True
   while changed:
    changed=False
    for bb in reversed(range(len(ct))):
     while ps[bb]<len(ct[bb]):
      label=ct[bb][ps[bb]]
      if ps[bb]<len(crib[bb]):
       aa=crib[bb][ps[bb]];origin=dc[bb][rs[aa]]
       if(qc[label]>=0 and qc[label]!=origin)or(oc[origin]>=0 and oc[origin]!=label):return False
       qc[label]=origin;oc[origin]=label
      elif qc[label]>=0:
       aa=next((j for j in range(A)if dc[bb][rs[j]]==qc[label]),None)
       if aa is None:return False
      else:break
      dc[bb]=[dc[bb][z]for z in pull('M61_A4',word,aa,A)];ps[bb]+=1;changed=True
   return True
  events=[json.loads(s)for s in(G/f'outputs/trace_p{i}.jsonl').read_text().splitlines()if '"trace"'in s]
  points=[]
  while True:
   changed=True
   while changed:
    changed=False
    for b in reversed(range(len(ct))):
     while pos[b]<len(ct[b]):
      lab=ct[b][pos[b]]
      if pos[b]<len(crib[b]):
       a=crib[b][pos[b]];bind(lab,decks[b][rs[a]])
      elif q[lab]>=0:a=next(j for j in range(A)if decks[b][rs[j]]==q[lab])
      else:break
      advance(b,a);changed=True
   active=[b for b in reversed(range(len(ct)))if pos[b]<len(ct[b])]
   if not active:break
   b=max(active,key=lambda b:pos[b]);lab=ct[b][pos[b]];candidates=[]
   for a in range(A):
    site=decks[b][rs[a]]
    if owner[site]>=0:continue
    d=decks[b][:];h=hist[b][:];t=pos[b];letter=a;score=0.;forced=0;bad=False
    while True:
     score+=lp(h,letter);h.append(letter);t+=1;forced+=1;d=[d[z]for z in pull('M61_A4',word,letter,A)]
     if t>=len(ct[b]):break
     ll=ct[b][t];origin=site if ll==lab else q[ll]
     if origin<0:break
     letter=next((j for j in range(A)if d[rs[j]]==origin),None)
     if letter is None or(t<len(crib[b])and letter!=crib[b][t]):bad=True;break
    candidates.append(dict(letter=a,site=site,forced=forced,raw_logp=score,bad=bad,rank_score=-1e90 if bad else score,mean_logp=score/forced))
   candidates.sort(key=lambda c:(-c['rank_score'],c['letter']));
   for candidate in candidates:candidate['survives_all_body_forcing']=child_survives(b,lab,candidate)
   survivors=[c for c in candidates if c['survives_all_body_forcing']];truth=next(c for c in candidates if c['site']==ans['q'][lab]);rank=candidates.index(truth)+1;filtered_rank=survivors.index(truth)+1;trace=events[len(points)]
   assert (b,pos[b],lab,rank)==(trace['body'],trace['position'],trace['label'],trace['rank'])
   normalized=sorted(candidates,key=lambda c:(c['bad'],-c['mean_logp'],c['letter']));nr=normalized.index(truth)+1
   point=dict(all_body_filtered_rank_diagnostic=filtered_rank,all_body_surviving_choices=len(survivors),higher_choices_immediately_refuted=sum(not c['survives_all_body_forcing']for c in candidates[:rank-1]),plant=i,binding=len(points),body=b,position=pos[b],label=lab,rank=rank,normalized_rank_diagnostic_only=nr,choices=len(candidates),truth_forced=truth['forced'],best_forced=candidates[0]['forced'],truth_raw_logp=truth['raw_logp'],best_raw_logp=candidates[0]['raw_logp'],truth_mean_logp=truth['mean_logp'],best_mean_logp=max(c['mean_logp']for c in candidates if not c['bad']),candidates=candidates)
   points.append(point);bind(lab,truth['site']);advance(b,truth['letter'])
  assert len(points)==len(events)and hist==ans['text']
  compact.append(dict(filtered_nonfirst=sum(x['all_body_filtered_rank_diagnostic']>1 for x in points),filtered_ranks=[x['all_body_filtered_rank_diagnostic']for x in points],higher_choices_immediately_refuted=sum(x['higher_choices_immediately_refuted']for x in points),plant=i,A=A,bindings=len(points),nonfirst=sum(x['rank']>1 for x in points),rank_minus_one_sum=sum(x['rank']-1 for x in points),max_rank=max((x['rank']for x in points),default=0),ranks=[x['rank']for x in points],normalized_diagnostic_nonfirst=sum(x['normalized_rank_diagnostic_only']>1 for x in points),normalized_diagnostic_rank_sum=sum(x['normalized_rank_diagnostic_only']-1 for x in points),wrong_first_shorter_than_truth=sum(x['rank']>1 and x['best_forced']<x['truth_forced']for x in points),true_forced_lengths=[x['truth_forced']for x in points],independent_native_rank_replay=True))
  detail.extend(points)
 write(G/'truth_rank_global_anatomy.json',detail);write(R/'ANATOMY_GLOBAL1013.json',dict(rows=compact,detail_sha256=sha(G/'truth_rank_global_anatomy.json'),normalized_score_status='Posthoc diagnosis only: simulate the base engine all-body forced child before ranking; no alternative solver is run and no recovery/gate credit is granted.',scope='Truth path is revealed only after all12pilot outputs are sealed. Each native candidate rank is independently recomputed.'))
 clock('stage6_global_anatomy_complete')
if __name__=='__main__':main()
