"""Exact step327 count and likelihood functions, without its raw-input driver."""
import itertools,math
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
PAIRS=[{'i':i,'j':j,'opening':p,'pair':NAMES[i]+'/'+NAMES[j]} for (i,j),p in zip(itertools.combinations(range(9),2),PREFIX) if p in (5,9,20,24)]
def burst_lengths(mask,opening):
 out=[];t=opening
 while t<len(mask):
  if mask[t]:t+=1;continue
  j=t
  while j<len(mask) and not mask[j]:j+=1
  if t>0 and mask[t-1] and j<len(mask) and mask[j]:out.append(j-t)
  t=j
 return out

def likelihood(bursts,spectra):
 logs={r:sum(math.log(spectra[r]['probabilities'][min(b,25)-1]) for b in bursts) for r in ('LF4','LF3','K0')}
 ratios={r:{s:math.exp(max(-700,min(700,logs[r]-logs[s]))) for s in logs if s!=r} for r in logs}
 order=sorted(logs,key=lambda r:(-logs[r],r));best=order[0];margin=math.exp(min(700,logs[best]-logs[order[1]]))
 return {'log_composite_likelihood':logs,'likelihood_ratios':ratios,'best':best,'best_vs_next':margin,'fingerprint_threshold_met':margin>=20}

def counts(S,spectra,pairs=PAIRS):
 rows=[];pooled=[]
 for p in pairs:
  i,j,o=p['i'],p['j'],p['opening'];mask=[a==b for a,b in zip(S[i],S[j])]
  assert all(mask[:o]) and not mask[o]
  later=[t for t in range(o,len(mask)) if mask[t]];end=max(later)+1 if later else o
  assert not any(mask[end:])
  # Include the final opening equality as a left-flank anchor; exclude all
  # terminal unequal ticks, including the first all-later-unequal tick.
  bs=burst_lengths(mask[:end],o);pooled+=bs
  rows.append({**p,'aligned_length':len(mask),'window_start_one_based':o+1,'last_included_one_based':end,'first_all_later_unequal_one_based':end+1 if end<len(mask) else None,'postopening_window_length':end-o,'postopening_mask':''.join('=' if v else '!' for v in mask[o:end]),'burst_lengths':bs,**likelihood(bs,spectra)})
 return {'pairs':rows,'total_bursts':len(pooled),'burst_lengths':pooled,'aggregate':likelihood(pooled,spectra),'scope':'One count-only read, common reset c0 excluded; raw label values not retained here. Truncation is after the last aligned equality, or the opening if there is no return. Spectra were frozen using main k1–k4 counts, equal pair counts per k; no source/edit weight fitting. Products across bursts and overlapping message pairs are descriptive composite likelihoods, not calibrated Bayes factors or independent evidence.'}
