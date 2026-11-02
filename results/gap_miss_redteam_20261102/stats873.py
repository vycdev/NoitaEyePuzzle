"""Frozen rank statistics and the actual first-match label path."""
from core873 import *
import numpy as np
from scipy import stats
def protocol():
 p=dict(step=873,created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),eye_placements_computed=False,source='SB3L source868, books rotated759; independent I_ARC encoder873, FIFO3',n_main=4096,shrink_n=2048,main_cap_seconds=3600,pilot_n=1024,seeds=dict(rebuild=873100000,bound_keys=873200000,bound_sources=873210000,pilot=873300000,main=873500000),gap_coordinates=list(range(2,13)),split='Within each alphabet, sorted trial order alternating calibration/test by within-alphabet index; disjoint IDs, half each. Pooled estimates mix A27/A30 equally.',T_max='Per-gap randomized rank within integer ties against calibration half: q=(count< + u*(count= +1))/(n_cal+1), with u from SHA256(873,rank,queryID,gap)/2^64. Two-sided tail 2min(q,1-q); T_max is minus minimum tail. Larger is more extreme. Placement (1+number test T>=query T)/(n_test+1). Each reference row uses its own frozen ID and the same calibration. Deterministic tie randomness is not selected from Eye results.',T_maha='sqrt(count+3/8), calibration mean and unbiased covariance, inverse via eigh with eigenvalue floor1e-8*trace(cov)/11. Quadratic distance. Test half supplies upper rank as for T_max.',conditions=['unconditional','LATE5','CMm5 report-only'],alphabet_reports=['pooled equal mixture','A27','A30'],report_only=dict(per_gap='two-sided calibrated rank tails',W='2gap2+gap3, inclusive lower add-one placement',gap_box='2<=g2<=8,3<=g3<=15,18<=g4<=34',log_likelihood='Gaussian on same sqrt transform/calibration fit; Eye log density and heldout lower placement; no family verdict'),controls=['gap counter off by one','closure counter capped','Eye gaps changed after freeze','overlapping cal/test IDs','wrong machine reference','encoder bank-preservation violation','bound checker non-lawful bank'],calibration=dict(n_heldout=1024,test='KS uniform on production inclusive placements, pooled; alpha .002 separately for the two statistics; conditional/split report only'),power=dict(n=1024,one_observation=True,gap2='Binomial(original_gap2,5/18.8)',gap4='floor(original_gap4*(26/13.4)+U), independent deterministic frozen U',gate='at least one of T_max,T_maha has empirical power>=.80 at placement<.05; otherwise UNPOWERED and no main or Eye placement',other_effects=['868 QUARANTINE','866 K0P F1L/FSL'],effect_seed='873,power,rowID'),labels_first_match=['FAILED_CONTROL','INCOMPLETE','UNPOWERED','BOUND_BROKEN','REBUILD_DISAGREES','MISS_REAL','MISS_WEAK','MISS_MIXED'],label_rule='MISS_REAL iff all four pooled placements(Tmax/Tmaha unconditional/LATE5)<.01; MISS_WEAK iff all four>.05; else MISS_MIXED. Missing required eligible reference => INCOMPLETE. CMm5 and split placements are report only.',posthoc=['Task and statistics devised with Eye gaps exposed','choice of gaps2-12 and selection of short-gap objection','historical source and map/site assumptions','W and gap box','LATE5/CMm5 gates'],eye_inputs=[dict(path=str(ROOT/x),sha256=sha(ROOT/x)) for x in ['results/coded_reader_cover_20261030/EYE_GAPS.json','results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json']],code_pins={x.name:sha(x) for x in D.glob('*873.*')})
 p['pooling_detail']='Within each condition, retain the same number per language: take each language first min(n_en,n_fi) by SHA256(873,balance,rowID). Then alternate sorted trials within language into calibration/test. No outcome-based retention; thus the pooled prior remains half A27/half A30 even within each condition. Missing language is reported explicitly.'
 p['eye_pooled_hash']=hashlib.sha256(canon(read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled']).encode()).hexdigest()
 write(D/'PROTOCOL.json',p);write(D/'PROTOCOL_SHA256.json',dict(sha256=sha(D/'PROTOCOL.json')))
 return p
def rowid(r):return str(r.get('family',r.get('arm',r.get('id','I_ARC'))))+':'+str(r['trial'])
def uniform(*x):return (seed(*x)+.5)/2**64
def split_rows(rows):
 cal=[];test=[]
 for lang in sorted(set(r.get('language','none') for r in rows)):
  rr=sorted([r for r in rows if r.get('language','none')==lang],key=lambda r:r['trial'])
  cal+=rr[::2];test+=rr[1::2]
 return cal,test
def audit_reference(cal,test,expected_family=None):
 assert not {rowid(r) for r in cal}&{rowid(r) for r in test},'overlapping calibration/test IDs'
 if expected_family is not None:assert all(r.get('family')==expected_family for r in cal+test),'wrong machine reference'
def balanced_rows(rows):
 langs=set(r.get('language') for r in rows)
 if langs=={'en','fi'}:
  n=min(sum(r.get('language')==l for r in rows) for l in ['en','fi'])
  return [r for l in ['en','fi'] for r in sorted([r for r in rows if r.get('language')==l],key=lambda r:seed('balance',rowid(r)))[:n]]
 return rows
class Reference:
 def __init__(self,rows,expected_family=None):
  self.cal,self.test=split_rows(balanced_rows(rows))
  audit_reference(self.cal,self.test,expected_family)
  assert len(self.cal)>=12 and len(self.test)>=12
  self.X=np.array([r['gaps'] for r in self.cal],float);Z=np.sqrt(self.X+3/8);self.mu=Z.mean(0);self.cov=np.cov(Z,rowvar=False)
  ev,V=np.linalg.eigh(self.cov);floor=max(1e-12,1e-8*float(np.trace(self.cov))/11);ev=np.maximum(ev,floor);self.inv=(V/ev)@V.T;self.logdet=float(np.log(ev).sum());self.n=len(self.cal)
  self.test_scores=np.array([self.score(r['gaps'],rowid(r)) for r in self.test]);self.test_loglik=-.5*(11*np.log(2*np.pi)+self.logdet+self.test_scores[:,1])
 def tails(self,x,ID):
  x=np.array(x);lo=(self.X<x).sum(0);ties=(self.X==x).sum(0);u=np.array([uniform('rank',ID,g) for g in range(2,13)])
  q=(lo+u*(ties+1))/(self.n+1);return 2*np.minimum(q,1-q)
 def score(self,x,ID):
  z=np.sqrt(np.array(x)+3/8)-self.mu
  return [-float(min(self.tails(x,ID))),float(z@self.inv@z)]
 def place(self,x,ID):
  s=self.score(x,ID);p=(1+(self.test_scores>=s).sum(0))/(len(self.test)+1)
  ll=-.5*(11*np.log(2*np.pi)+self.logdet+s[1]);W=np.array([2*r['gaps'][0]+r['gaps'][1] for r in self.test])
  return dict(T_max=float(p[0]),T_maha=float(p[1]),n_cal=len(self.cal),n_test=len(self.test),per_gap=self.tails(x,ID).tolist(),W_lower=float((1+(W<=2*x[0]+x[1]).sum())/(len(W)+1)),gaussian_log_likelihood=float(ll),gaussian_lower_placement=float((1+(self.test_loglik<=ll).sum())/(len(self.test)+1)))
def final_label(controls,incomplete,power,bound_broken,rebuild_disagrees,placements=None):
 if not controls:return 'FAILED_CONTROL'
 if incomplete:return 'INCOMPLETE'
 if max(power.values(),default=0)<.80:return 'UNPOWERED'
 if bound_broken:return 'BOUND_BROKEN'
 if rebuild_disagrees:return 'REBUILD_DISAGREES'
 if placements is None:return 'INCOMPLETE'
 p=[placements[c][s] for c in ['unconditional','LATE5'] for s in ['T_max','T_maha']]
 if all(x<.01 for x in p):return 'MISS_REAL'
 if all(x>.05 for x in p):return 'MISS_WEAK'
 return 'MISS_MIXED'
def summarize_family(rows,eye):
 out={}
 for language in ['pooled','en','fi']:
  rr=rows if language=='pooled' else [r for r in rows if r.get('language')==language]
  out[language]={}
  for condition in ['unconditional','LATE5','CMm5']:
   ss=rr if condition=='unconditional' else [r for r in rr if r[condition]]
   if len(ss)<24:out[language][condition]=dict(status='NOT_AVAILABLE_SMALL_CONDITION',n=len(ss));continue
   fit=Reference(ss);out[language][condition]=fit.place(eye,'Eye')
   out[language][condition]['box_rate']=sum(2<=r['gaps'][0]<=8 and 3<=r['gaps'][1]<=15 and 18<=r['gaps'][2]<=34 for r in ss)/len(ss)
 return out
