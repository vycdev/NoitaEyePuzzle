"""Single stage5: authenticated committed scalar receipts only; no ciphertext."""
from common887 import *
from stats887 import *
from battery887 import SPECS,EYE1,EYE2
from analyze887 import load,TEXTS
from final887 import finalize

def receipt(path):
 raw=subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT);h=hashlib.sha256(raw).hexdigest();assert h==sha(ROOT/path),'working receipt differs from commit';return json.loads(raw),dict(path=path,git_blob=subprocess.check_output(['git','rev-parse','HEAD:'+path],cwd=ROOT,text=True).strip(),sha256=h,bytes=len(raw))
def kde_lr(eye,a,b,tag):
 a=np.array(a);b=np.array(b);h=max(.15,1.06*np.std(np.r_[a,b])*min(len(a),len(b))**(-.2));ka=-.5*((eye-a)/h)**2;kb=-.5*((eye-b)/h)**2
 def logmean(v):return logsumexp(v)-math.log(len(v))
 point=(logmean(ka)-logmean(kb))/math.log(2);rng=np.random.default_rng(seed('LR',tag));boot=[]
 for _ in range(2000):boot.append((logmean(rng.choice(ka,len(ka)))-logmean(rng.choice(kb,len(kb))))/math.log(2))
 return dict(log2_LR=float(point),interval=np.quantile(boot,[.025,.975]).tolist(),bandwidth=h,score=float(eye),n_K=len(a),n_W=len(b),score_range_K=[float(min(a)),float(max(a))],score_range_W=[float(min(b)),float(max(b))],score_percentile_K=float((sum(a<eye)+.5*sum(a==eye))/len(a)),score_percentile_W=float((sum(b<eye)+.5*sum(b==eye))/len(b)),outside_both_score_ranges=not(min(a)<=eye<=max(a))and not(min(b)<=eye<=max(b)))
def two_sample(eye,rows,feature):
 # One common reference shared by Eye and calibration. Empirical rank only.
 reference=[];calibration=[]
 for group in sorted({(r['text'],r['language'])for r in rows}):
  values=[r['features'][feature]for r in rows if(r['text'],r['language'])==group];mid=len(values)//2;reference.extend(values[:mid]);calibration.extend(values[mid:])
 ref=np.asarray(reference,float);cal=np.asarray(calibration,float);m=len(ref);mu=ref.mean();den=math.sqrt(float(ref.var(ddof=1))*(1+1/m))
 if den==0:
  score=abs(eye-mu);scores_=abs(cal-mu)
 else:score=abs(eye-mu)/den;scores_=abs(cal-mu)/den
 rank=(sum(scores_<score)+.5*sum(scores_==score)+.5)/(len(cal)+1)
 return dict(eye=float(eye),reference_mean=float(mu),n_reference=m,n_calibration=len(cal),absolute_studentized_score=float(score),empirical_calibration_percentile=float(rank),empirical_two_sided_typicality=float(1-rank),method='text/language-balanced disjoint reference/calibration halves; calibration scores share one reference, no iid-uniform p claim')

def run():
 checkpoint('stage5_before');assert not(D/'PLACEMENT.json').exists(),'Eye placement already performed';seal=read(D/'MAIN_SEAL.json');f=read(D/'FREEZE.json');main=read(D/'MAIN_TABLES.json');models=read(D/'MODELS.json');test=load('main_test');train=load('main_train')
 for p,h in seal['files'].items():assert sha(D/p)==h,('main seal changed',p)
 # Exactly one authenticated receipt-ingestion block. No actual Eye packet exists here.
 a,pa=receipt(EYE1);b,pb=receipt(EYE2);eye={};used={}
 for n in set(sum(f['placeable'].values(),[])):
  q=SPECS[n]['eye'];obj=a if q[0]==EYE1 else b;key=q[1]
  if q[0]==EYE1:v=obj['values'][key.removeprefix('values.')]
  else:v=obj['full']['features'][key.removeprefix('full.')]
  if len(q)==3:v=v[q[2]]
  eye[n]=float(v);used[n]=dict(receipt=q[0],selector=([q[1].replace('full.','full.features.',1)]if q[0]==EYE2 else q[1:]),frozen_feature=n,value=float(v))
 write(D/'EYE_RECEIPT_LOAD.json',dict(stage='sealed stage5',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),receipts=[pa,pb],features=used,raw_ciphertext_reads=0,placement_ingestion_blocks=1,attempt='schema repaired after initial attempt stopped before scoring',receipt_reload_deviation='Original sealed parser expected full.C.*, actual committed wrapper is full.features.C.*; initial attempt and schema inspection reread committed metadata, see PLACEMENT_SCHEMA_REPAIR.json.',early_import_deviation='See SCHEMA_ADDENDUM.md; unused legacy reporting import during invariance and initial positive. Also see PLACEMENT_SCHEMA_REPAIR.json for the post-seal metadata reload.'))
 out={}
 for setting in ['NAT','DOOR']:
  te=[r for r in test if r['setting']==setting];m=models[setting]['placeable'];assert m['names']==f['placeable'][setting];z=scores(m,te);ep=dict(features=eye);score=float(scores(m,[ep])[0]);placement={}
  for text in ['pooled',*TEXTS]:
   ix=np.array([i for i,r in enumerate(te)if text=='pooled'or r['text']==text]);k=np.array([te[i]['y']for i in ix]);placement[text]=kde_lr(score,z[ix][k==1],z[ix][k==0],(setting,text))
  features={}
  for q in main[setting]['significant']:
   n=q['feature'];text=q['text']
   if n not in eye:continue
   rs=[r for r in te if text=='pooled'or r['text']==text];features[text+'/'+n]={str(y):two_sample(eye[n],[r for r in rs if r['y']==y],n)for y in [0,1]}
  out[setting]=dict(placement=placement,significant_feature_placement=features,label=main[setting]['label'],only_unplaceable=main[setting]['only_unplaceable'])
 # Every final fault uses this same production wrapper.
 witnesses=list(lines(G/'invariance_packets.jsonl'));ww=next(x for x in witnesses if x['packet']['route']=='W');kw=next(x for x in witnesses if x['packet']['route']=='K')
 ctx=dict(invariance=read(D/'INVARIANCE.json'),train=train,test=test,witnesses=[(kw['packet'],kw['key']),(ww['packet'],ww['key'])],reference_method='disjoint_calibration_shared_reference_empirical',placement_features=used)
 verdict=finalize(ctx,out,read(D/'CONTROLS.json')['positive_pass']);assert verdict['label']!='FAILED_CONTROL',verdict
 write(D/'PLACEMENT.json',dict(label=verdict['label'],settings=out,receipts=[pa,pb],frozen_placement_features=f['placeable'],scope='K/W synthetic score-density LR, equal comparison priors; not posterior cipher odds. One scalar Eye object, no per-message claim.',readable_unknown_text=False));checkpoint('stage5_complete',label=verdict['label'])
if __name__=='__main__':run()
