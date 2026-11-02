"""Train-only one-dimensional density ratios and the production decision path."""
from runtime900 import *
from scipy.special import logsumexp,expit
from scipy.stats import mannwhitneyu
from features900 import NAMES,measure
CONTRASTS={'KW':['W_N1','K_N1'],'KW_DOOR':['AW03_A22','AK03_A22'],'SMALL':['I_ARC','B2'],'REPORT':['I_ARC','K0P'],'POSITIVE':['I_ARC','CL1'],'NULL':['I_ARC_0','I_ARC_1']}
def auc(a,b):return float(mannwhitneyu(b,a,alternative='two-sided',method='asymptotic').statistic/(len(a)*len(b)))
def fit(a,b):
 a=np.asarray(a,float);b=np.asarray(b,float);sd=float(np.std(np.r_[a,b]));h=max(.05*sd,1.06*sd*(len(a)+len(b))**(-.2),1e-6)
 return dict(negative=a.tolist(),positive=b.tolist(),bandwidth=h,sd=sd)
def logdensity(x,values,h):
 z=np.asarray(x,float).reshape(-1,1);v=np.asarray(values,float)
 return logsumexp(-.5*((z-v)/h)**2,axis=1)-math.log(len(v)*h*math.sqrt(2*math.pi))
def score(x,m):return(logdensity(x,m['positive'],m['bandwidth'])-logdensity(x,m['negative'],m['bandwidth']))/math.log(2)
def calibration(a,b):
 rs=[]
 for lo,hi in [(-float('inf'),-2),(-2,0),(0,2),(2,float('inf'))]:
  na=int(np.sum((a>=lo)&(a<hi)));nb=int(np.sum((b>=lo)&(b<hi)))
  rs.append(dict(LR_bin=[None if not math.isfinite(lo)else lo,None if not math.isfinite(hi)else hi],negative=na,positive=nb,observed_positive_share=nb/(na+nb)if na+nb else None))
 return rs
def evaluate(rs,contrast,text):
 neg,pos=CONTRASTS[contrast];out={}
 groups={(split,m):[r for r in rs if r['text']==text and r['machine']==m and r['split']==split]for split in ('train','test')for m in (neg,pos)}
 assert all(len(v)==256 for v in groups.values()),{str(k):len(v)for k,v in groups.items()}
 for j,name in enumerate(NAMES):
  tr0=[r['features'][j]for r in groups['train',neg]];tr1=[r['features'][j]for r in groups['train',pos]]
  te0=[r['features'][j]for r in groups['test',neg]];te1=[r['features'][j]for r in groups['test',pos]]
  model=fit(tr0,tr1);s0=score(te0,model);s1=score(te1,model);au=auc(s0,s1)
  p0=float(np.mean(s0<=-2));p1=float(np.mean(s1>=2))
  out[name]=dict(AUC=au,correct_two_bit_negative=p0,correct_two_bit_positive=p1,power_min=min(p0,p1),passes=bool(au>=.75 and min(p0,p1)>=.60),model=model,calibration=calibration(s0,s1),n_train_arm=256,n_test_arm=256)
 return out
def validate(rs,controls,eye=None,check_measure=False):
 ids=[r['packet_id']for r in rs];assert len(ids)==len(set(ids)),'DUPLICATED_PACKET_ID'
 for r in rs:
  assert r['feature_source']=='ciphertext_only','MACHINE_TAG_LEAK'
  assert len(r['features'])==16 and np.isfinite(r['features']).all(),'FEATURE_SCHEMA'
  assert digest(r['S'])==r['cipher_hash'],'CIPHER_HASH'
 if check_measure:
  for r in rs:assert np.allclose(measure(r['S']),r['features'],rtol=1e-10,atol=1e-12),'REMEASUREMENT'
 train={r['cipher_hash']for r in rs if r['split']=='train'};test={r['cipher_hash']for r in rs if r['split']=='test'}
 assert not train&test,'TRAIN_TEST_OVERLAP'
 if eye:
  assert eye['receipt']=='data/derived/messages.json'and eye['committed']and eye['freeze_verified'],'WRONG_EYE_RECEIPT'
 assert controls.get('positive_pass',False),'POSITIVE_POWER'
 assert controls.get('null_pass',False),'NULL_SEPARATION'
 assert controls.get('invariance_pass',False),'RELABEL_INVARIANCE'
 assert controls.get('faults_pass',False),'FAULT_MISSED'
 return True
def final_label(rs,controls,parts=None,eye=None,check_measure=False):
 try:validate(rs,controls,eye,check_measure)
 except (AssertionError,ValueError,KeyError,IndexError)as e:return dict(label='FAILED_CONTROL',reason=str(e))
 if parts is None:return dict(label='CONTROLS_OK')
 if not parts.get('separator',False):return dict(label='NO_SEPARATOR')
 if eye is None:return dict(label='SEPARATOR_EYE_MIDDLE',reason='placement not yet evaluated')
 if eye['outside_both']:return dict(label='EYE_OUTSIDE_BOTH')
 lo,hi=eye['LR95'];point=eye['LR_bits']
 if (lo>0 or hi<0)and abs(point)>=2:return dict(label='SEPARATOR_PLACES_EYE',favoured='positive'if point>0 else'negative')
 return dict(label='SEPARATOR_EYE_MIDDLE')
