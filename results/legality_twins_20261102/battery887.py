"""Frozen ciphertext-only, global-face-relabel-invariant battery; no Eye inputs."""
from common887 import *
from observe887 import observe,O
import numpy as np
from scipy.stats import rankdata
OPEN=[24,24,24,5,9,5,20,20,20]
LONG=[(13,16),(17,24),(25,32),(33,48),(49,64)]
EYE1='results/marathon51_20261102/EYE_COMPARATOR.json'
EYE2='results/discriminator_ceiling_v3_20261029/EYE_READ.json'
def flat(seq,bins=83):
 c=collections.Counter(seq);n=sum(c.values());return (bins*sum(v*v for v in c.values())-n*n)/n if n else 0.
def rho(e,w):
 a=rankdata(e);b=rankdata(w);a-=a.mean();b-=b.mean();den=np.linalg.norm(a)*np.linalg.norm(b);return float(a@b/den)if den else 0.
def specs():
 out={}
 def add(n,d,eye=None):out[n]=dict(definition=d,code='battery887.py:measure',eye=eye)
 for g in range(2,13):add('G'+str(g),f'Sum over all nine bodies and t with t+{g}<n of [c[t]=c[t+{g}]].',[EYE1,'values.gaps',g-2])
 for a,b in LONG:add(f'G{a}_{b}',f'Sum of within-body equality counts at every lag {a} through {b}, inclusive.')
 for n in ['S2','R','J','M','largest','passages','closures','closures_m','noncommuting','triangle','triangle_fail','LATE5','CMm5','JOINT51','E8','Omega']:
  defs={'S2':'Sum lag1..32 after first pairwise divergence, excluding divergence; all36 pairs.','R':'Total positions in nontrivial canonical-isomorph union-find components.','J':'Number of nontrivial components.','M':'Number of same-body-pair/same-offset strictly-overlapping merged canonical spans.','largest':'Largest nontrivial component size, zero if none.','passages':'Number canonical maximal isomorph spans: >=24 long, >=3 repeats, <=1/4 identities, after per-body maximum prior LCP.','closures':'Exact uncapped oriented simple-body zero-offset cycles with nonempty shared interval, canonical root/reversal, all9 bodies.','closures_m':'Same exact cycle count on merged spans.','noncommuting':'Count defined noncommuting partial-map compositions over all span pairs, excluding both in the frozen5-known-span set.','triangle':'Largest distinct-face identity agreement on any valid zero-offset triangle with no failures.','triangle_fail':'Total failed face agreements over directed valid triangles.','LATE5':'45<=S2<=95,b0<=6,b1>=8,b2<=24,b3>=28,b4<=24.','CMm5':'Frozen observer881 CMm5: map, closure, algebra and return gates plus largest<=5.','JOINT51':'LATE5 and G2 in[2,8],G3 in[3,15],G4 in[18,34].','E8':'(b0+b1)/S2,0 if S2=0.','Omega':'(G3+G5+G7+G9+G11)/sum(G2..G12),0 if denominator0.'}
  eye=[EYE1,'values.'+n] if n in ['S2','R','J','M','largest','passages','closures','closures_m','noncommuting','triangle','triangle_fail','LATE5','CMm5','JOINT51','E8','Omega']else None
  add(n,defs[n],eye)
 for i,(a,b)in enumerate([(1,4),(5,8),(9,16),(17,32),(33,64)]):add('B'+str(i),f'Raw post-first-divergence pairwise return count at offsets{a}..{b}.',[EYE1,'values.bins',i])
 for n in ['flatness','b','bc','T_b','T_bc','EW_b']:
  desc={'flatness':'Chi-square83 on all1027 labels:83*sum(count²)/N-N.','b':'Chi-square83 after removing fixed OPEN prefix positions.','bc':'Chi-square83 after OPEN plus both endpoints of every canonical isomorph.','T_b':'Chi-square6806 on directed adjacent unequal pairs whose two endpoints survive OPEN mask.','T_bc':'Same pair chi-square with OPEN and canonical-isomorph endpoints removed.','EW_b':'Spearman midrank correlation of all83 pooled even-indexed versus odd-indexed body suffix counts after OPEN.'}
  add(n,desc[n],[EYE2,'full.C.'+n])
 add('C6','83/N times sum over body pairs and faces 2*(n_ia-N_i/83)*(n_ja-N_j/83), suffixes after OPEN.')
 add('EW_bc','Same EW_b Spearman definition with both OPEN and canonical span endpoints removed.')
 for q in [0,25,50,75,90,100]:add('FREQ_Q'+str(q),f'Linear-interpolated percentile{q} of sorted all83 pooled label counts, including zeros.')
 add('FREQ_ENTROPY','Natural-log entropy of pooled all83 output-label distribution,0log0=0.')
 add('OPEN_LCP_SUM','Sum of all36 pairwise initial common-prefix lengths.')
 add('OPEN_MASK_COUNT','Number of prefix-mask positions removed; fixed OPEN sums to151.')
 # Six prediction-directed features, frozen before any task packet.
 for n,d in [('GUARD_G2_BODY','G2 count with both endpoints after fixed OPEN.'),('GUARD_G2_START8','G2 count whose first endpoint is in t0..7.'),('GUARD_ABABAB','Count6-character windows of period2 (ABA BAB), all bodies.'),('GUARD_G2_MAXFACE','Maximum over83 labels of their contribution to total G2.'),('GUARD_G2_DISPERSION','Population variance over9 per-body G2 counts.'),('GUARD_MAXFREQ_BODY','Mean over9 bodies of maximum label suffix frequency after OPEN.')]:add(n,d)
 return out
SPECS=specs();NAMES=list(SPECS)
def measure(S,return_row=False):
 r=observe(S);out={}
 for g,v in zip(range(2,13),r['gaps']):out['G'+str(g)]=v
 for a,b in LONG:out[f'G{a}_{b}']=sum(s[t]==s[t+g]for s in S for g in range(a,b+1)for t in range(len(s)-g))
 for n in ['S2','R','J','M','largest','passages','closures','closures_m','noncommuting','triangle','triangle_fail','LATE5','CMm5','JOINT51','E8','Omega']:out[n]=r[n]
 for i,v in enumerate(r['bins']):out['B'+str(i)]=v
 base=[set(range(o))for o in OPEN];mask=[set(x)for x in base]
 for i,j,d,s,t in r['windows']:mask[i].update(range(s,t));mask[j].update(range(s+d,t+d))
 all_=sum(S,[]);out['flatness']=flat(all_)
 for name,m in [('b',base),('bc',mask)]:
  U=[[a for t,a in enumerate(s)if t not in m[i]]for i,s in enumerate(S)];out[name]=flat(sum(U,[]))
  out['T_'+name]=flat([(s[t],s[t+1])for i,s in enumerate(S)for t in range(len(s)-1)if t not in m[i]and t+1 not in m[i]],6806)
  cs=[collections.Counter(u)for u in U];E=[sum(cs[i][a]for i in range(0,9,2))for a in range(83)];W=[sum(cs[i][a]for i in range(1,9,2))for a in range(83)];out['EW_'+name]=rho(E,W)
  if name=='b':
   ns=list(map(len,U));out['C6']=83*math.fsum(2*(cs[i][a]-ns[i]/83)*(cs[j][a]-ns[j]/83)for i,j in itertools.combinations(range(9),2)for a in range(83))/sum(ns)
 f=collections.Counter(all_);v=sorted(f[a]for a in range(83))
 for q in [0,25,50,75,90,100]:out['FREQ_Q'+str(q)]=float(np.percentile(v,q))
 out['FREQ_ENTROPY']=-sum(n/1027*math.log(n/1027)for n in v if n)
 out['OPEN_LCP_SUM']=sum(next((t for t,(a,b)in enumerate(zip(s,u))if a!=b),min(len(s),len(u)))for s,u in itertools.combinations(S,2));out['OPEN_MASK_COUNT']=sum(OPEN)
 out['GUARD_G2_BODY']=sum(s[t]==s[t+2]for i,s in enumerate(S)for t in range(OPEN[i],len(s)-2))
 out['GUARD_G2_START8']=sum(s[t]==s[t+2]for s in S for t in range(8))
 out['GUARD_ABABAB']=sum(all(s[t+j]==s[t+j+2]for j in range(4))for s in S for t in range(len(s)-5))
 counts=collections.Counter(s[t]for s in S for t in range(len(s)-2)if s[t]==s[t+2]);out['GUARD_G2_MAXFACE']=max(counts.values(),default=0)
 out['GUARD_G2_DISPERSION']=float(np.var([sum(s[t]==s[t+2]for t in range(len(s)-2))for s in S]))
 out['GUARD_MAXFREQ_BODY']=float(np.mean([max(collections.Counter(s[o:]).values())/(len(s)-o)for s,o in zip(S,OPEN)]))
 assert set(out)==set(NAMES);out={n:float(out[n])for n in NAMES};assert all(math.isfinite(x)for x in out.values())
 return (out,r)if return_row else out

def freeze_battery():
 checkpoint('stage1_battery_before')
 lines=['# Step887 battery frozen before any new packet','','Prediction: K permits bank returns that W rejects. Its live guard redirects selected adjacent collisions to one spare site without changing the action tape. K may therefore slightly suppress the shortest returns, increase sparse periodic/burst patterns or concentrate per-label frequencies; the cheaper K action prior may shift transition concentration. The effects should be small under the observed 1–2 selected redirects per packet. Directional predictions are descriptive; all tests are two-sided.','','All features are invariant under one common permutation of the83 labels. No numerical face values, numeric face sums or label-index correlations enter.32 full packets will be renamed before controls. OPEN is fixed [24,24,24,5,9,5,20,20,20]; no omitted-message classifier is claimed. Canonical spans and full closure definitions reuse observer881 with886 uncapped9-body cycles.','','|Feature|Exact definition|Code|Committed Eye source candidate|','|---|---|---|---|']
 for n,q in SPECS.items():lines.append('|'+n+'|'+q['definition']+'|'+q['code']+'|'+(canon(q['eye'])if q['eye']else'NONE; separation only')+'|')
 lines+=['','Eye1 values aliases/schema will be authenticated at the single stage5 load. A candidate missing from the committed schema is dropped from placement; no raw ciphertext reconstruction. C.flatness/b/bc/T_b/T_bc/EW_b follow the full vector in the committed step346 receipt. Canonical event booleans may be derived solely from committed scalar/bin values.','','Pre-pilot constant rule: drop a feature iff its pooled pilot maximum equals its minimum within a setting; freeze retained names before main. Fixed classifier: train-only standardization and binary logistic loss plus slope L2 penalty10 (sum loss), unpenalized intercept. Same form for controls and main. No cross-validation, test selection, sign reversal or hyperparameter tuning. All-feature and placeable-only classifiers are fitted separately. Pilot/control split by independent namespaces; main train/test use disjoint namespaces and arm-specific independently seeded source/key draws. Balance EN/FI exactly. ROC AUC bootstrap2000 stratified packet resamples; two-sided Mann–Whitney features with ties and Holm across all battery features and both texts within each setting (plus pooled text tests). Own nulls use unchanged759 channel.','','Main significance uses held-out packets only. A feature drives separation if its Holm p<.01 in pooled or text-specific comparison. Every held-out packet contributing to any such feature is independently recounted for that feature;16 balanced packets per cell get the entire independent recount. Main wall plus sum of numerical child runtimes must be<3600s; clock cap12600s.','','Placement rule fixed now: score=placeable-only logistic logit, K positive. Equal prior score densities are Gaussian KDE with a common bandwidth max(.15,1.06*pooled_score_SD*n_arm^(-1/5)). LR=log2(mean K kernel / mean W kernel), evaluated in log space;2000 held-out packet bootstraps, fixed model/bandwidth. Report pooled and each text. Cross-reference two-sample feature placement uses disjoint heldout reference/calibration halves and a studentized absolute one-versus-reference deviation; calibration and Eye share a reference, so only empirical calibration ranks are reported, never iid-uniform p values. LR is conditional on synthetic laws, not cipher posterior odds. Overall rules exactly as owner prompt; SEPARATES driven only by unplaceable features gives SEPARATES_OPEN. AUC separation without an informative Eye LR is OPEN. If neither SEPARATES nor TWINS threshold applies, report INCONCLUSIVE (no forced label).']
 (D/'BATTERY.md').write_text('\n'.join(lines)+'\n');write(D/'BATTERY.json',dict(features=SPECS,classifier=dict(penalty=10,scale='training only'),bootstrap=2000,constant_rule='pilot pooled max==min',eye_values_loaded=False))
 checkpoint('stage1_battery_written',features=len(NAMES))
if __name__=='__main__':freeze_battery()
