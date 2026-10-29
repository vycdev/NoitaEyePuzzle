"""Supplemental saved-packet checks; no packet generation or decision changes."""
from common import *
import independent as V,onset
def main():
 verify();clock('Saved audit before coverage/pairing check');C=card();a=rows(GEN/'screen_packets.jsonl');score={(s['id'],s['trial']):s for s in rows(GEN/'screen_scores.jsonl')};checks=[];window=[];maxerr=0.
 # Chosen by catalog order and increasing generation order, independent of scores.
 for c in IDS:
  for q in [q for q in a if q['id']==c][:2]:
   assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);s=score[q['id'],q['trial']];err=max(abs(v[k]-s[k]) for k in v if v[k] is not None);maxerr=max(maxerr,err);assert err<1e-9
   w=V.equal_windows(q,OPEN);assert w['equal_window_pairs']>0;window.append(w);checks.append(dict(id=c,trial=q['trial'],decode=True,max_scalar_error=err))
 sources=collections.defaultdict(list)
 for q in a:sources[q['trial']].append(q)
 for t,ps in sources.items():assert len(ps)==8 and len({q['source_hash'] for q in ps})==1
 # Independently repeat all64 lag counts and opportunities on the12 chosen packets.
 lagchecks=[]
 for r in checks:
  q=next(q for q in a if (q['id'],q['trial'])==(r['id'],r['trial']));o=onset.recount(q['S']);hits=[0]*64;opp=[0]*64
  for i in range(9):
   for j in range(i+1,9):
    d=V.lcp(q['S'][i],q['S'][j]);limit=min(len(q['S'][i]),len(q['S'][j]))
    if not 0<d<limit:continue
    for t in range(d+1,min(limit,d+65)):
     k=t-d-1;opp[k]+=1;hits[k]+=q['S'][i][t]==q['S'][j][t]
  assert hits==o['lag_counts'] and opp==o['opportunities'];lagchecks.append(dict(id=q['id'],trial=q['trial'],lag64_exact=True))
 profiles={}
 for stage in ['pilot','screen','confirm']:
  ps=rows(GEN/(stage+'_packets.jsonl'));out={}
  for c in sorted({q['id'] for q in ps}):
   gs=[q for q in ps if q['id']==c];lag=[0]*32;op=[0]*32;fav=[];cross=[]
   for q in gs:
    o=onset.recount(q['S'])
    for k in range(32):lag[k]+=o['lag_counts'][k];op[k]+=o['opportunities'][k]
    f=set(q['key'].get('favorites',[]))
    if f:fav.append(sum(x in f for s,b in zip(q['S'],OPEN) for x in s[b:])/876)
    cross.extend(q['key'].get('crosses',[]))
   out[c]=dict(n=len(gs),lag_counts=lag,opportunities=op,lag8_bands=[sum(lag[k:k+8]) for k in [0,8,16,24]],pooled_rate=sum(lag)/sum(op),favorite_fraction=dist(fav),accepted_cross_mean=statistics.mean(cross) if cross else None)
  profiles[stage]=out
 save('SAVED_AUDIT.json',dict(status='PASS',purpose='Supplement32 fixedseed checks with2 first saved screen packets for EVERY encoder; no new draw or scoring-rule change. W3 absent from initial random32, so complete coverage is explicit.',independent_packets=12,independent_characters=12324,receipts=checks,max_scalar_error=maxerr,lag64_checks=lagchecks,paired_source_trials=len(sources),paired_cells_per_trial=8,equal_window_pairs=sum(x['equal_window_pairs'] for x in window),different_state_pairs=sum(x['different_state_pairs'] for x in window)))
 save('RETURN_PROFILES.json',dict(status='DESCRIPTIVE saved output only',warning='Pooled lag profiles are not independent lag samples or a tested flat-hazard model; do not alter frozen E8/JOINT decisions.',cohorts=profiles));clock('Saved audit checkpoint PASS')
if __name__=='__main__':main()
