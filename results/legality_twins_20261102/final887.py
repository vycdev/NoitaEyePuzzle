"""Production final-label wrapper; injected faults must fail here."""
from common887 import *
from battery887 import measure,SPECS,EYE1,EYE2
from sampler887 import audit

def validate_final(ctx):
 assert ctx['invariance']['passed'],'non-invariant battery'
 train=ctx['train'];test=ctx['test'];assert not(set(r['packet_hash']for r in train)&set(r['packet_hash']for r in test)),'training leakage into held-out'
 assert not(set(r['trial']for r in train)&set(r['trial']for r in test)),'source trial leakage'
 for p,k in ctx['witnesses']:
  audit(k);assert k['route']==p['route'],'K silently W'
  if p['route']=='K':assert any(set(k['read'])&{U[x]for x in k['read']}for U in k['actions']),'K witness silently whole-bank W'
 assert ctx['reference_method']=='disjoint_calibration_shared_reference_empirical','one shared reference is not iid uniform'
 for n,q in ctx.get('placement_features',{}).items():
  path=q['receipt'];assert path in [EYE1,EYE2],'non-committed Eye receipt'
  assert subprocess.run(['git','ls-files','--error-unmatch',path],cwd=ROOT,capture_output=True).returncode==0,'noncommitted path'
 if 'extractor'in ctx:
  p=ctx['witnesses'][0][0];pi=list(range(83));random.Random(seed('final-rename')).shuffle(pi);a=ctx['extractor'](p['S']);b=ctx['extractor']([[pi[x]for x in s]for s in p['S']]);assert a.keys()==b.keys()and max(abs(a[k]-b[k])for k in a)<1e-8,'non-invariant feature'
 return True

def decide(settings,positive=True):
 if not positive:return 'NOT_POWERED'
 if all(s['label']=='TWINS'for s in settings.values()):return 'TWINS'
 directions=[];setting_signs=[];separates=False;mixed=False
 for s in settings.values():
  separates|=s['label']=='SEPARATES'
  z=s.get('placement',{});splits=[q for k,q in z.items()if k in ['SB3L','FSL']]
  signs=[1 if q['interval'][0]>0 else -1 if q['interval'][1]<0 else 0 for q in splits]
  if 1 in signs and -1 in signs:mixed=True
  q=z.get('pooled')
  if q and not s.get('only_unplaceable',False):
   setting_signs.append(1 if q['interval'][0]>0 else -1 if q['interval'][1]<0 else 0)
  if q and s['label']=='SEPARATES'and not s.get('only_unplaceable',False):
   if q['log2_LR']>=2 and q['interval'][0]>0:directions.append(1)
   if q['log2_LR']<=-2 and q['interval'][1]<0:directions.append(-1)
 if mixed or(1 in setting_signs and -1 in setting_signs):return 'K_W_MIXED'
 if 1 in directions:return 'SEPARATES_K'
 if -1 in directions:return 'SEPARATES_W'
 if separates:return 'SEPARATES_OPEN'
 return 'INCONCLUSIVE'

def finalize(ctx,settings,positive=True):
 try:validate_final(ctx)
 except(AssertionError,ValueError,KeyError,IndexError)as e:return dict(label='FAILED_CONTROL',error=str(e))
 return dict(label=decide(settings,positive),error=None)
