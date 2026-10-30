from study680 import *
from scipy.stats import binom
CANDIDATES=['S0_R_8_1','S0_R_6_1','S3_R_6_3']
WEIGHTS={'REPAIRED_MECHANISM':{'Context':2,'Letter-dependent':-1,'Heavy':-1},'REPAIRED_SOURCE':{'Context':1,'Heavy':1,'Letter-dependent':-2}}
def paired(a,b):
 assert len(a)==len(b)
 w=sum(bool(x) and not bool(y) for x,y in zip(a,b));l=sum(bool(y) and not bool(x) for x,y in zip(a,b));m=w+l
 return dict(wins=w,losses=l,both=sum(bool(x) and bool(y) for x,y in zip(a,b)),neither=sum(not bool(x) and not bool(y) for x,y in zip(a,b)),zero_discordance=m==0,ties=len(a)-m,n=len(a),p=float(binom.sf(w-1,m,.5)) if m else 1.)
def qualifies(e,n,ke,kn,corner_p,band):return (e>=4) & (e*kn>=ke*n) & (corner_p<.01) & band

def compare_arm(rs,a,confirmation=False):
 b=a.split('_',1)[0]+'_K0';by={(r['id'],r['trial']):r for r in rs};ts=sorted(t for name,t in by if name==a and (b,t) in by)
 if not ts:return None
 vals=lambda name,f:[by[name,t][f] for t in ts]
 e=sum(vals(a,'E'));ke=sum(vals(b,'E'));c=paired(vals(a,'group_corner'),vals(b,'group_corner'));below=paired(vals(b,'E'),vals(a,'E'))
 bands={f:[quant([by[a,t][f] for t in ts if by[a,t]['group_corner']],.025),quant([by[a,t][f] for t in ts if by[a,t]['group_corner']],.975)] for f in ('R','J','M')}
 contains={f:lo is not None and lo<=v<=hi for (f,(lo,hi)),v in zip(bands.items(),(363,111,252))}
 ok=(e>=4 and below['p']>=.01 and c['p']<.01) if confirmation else qualifies(e,len(ts),ke,len(ts),c['p'],all(contains.values()))
 fails=[]
 if e<4:fails.append('fewer than four E')
 if confirmation:
  if below['p']<.01:fails.append('E significantly below same-source K0')
 elif e<ke:fails.append('E rate below same-source K0')
 if c['p']>=.01:fails.append('corners not above K0 at p<.01')
 if not confirmation and not all(contains.values()):fails.append('T outside within-corner band: '+','.join(f for f,x in contains.items() if not x))
 kl,kh=cp(ke,len(ts),.025);al,ah=cp(e,len(ts),.025)
 return dict(arm=a,baseline=b,n=len(ts),E=e,K0_E=ke,corner_test=c,E_below_K0=below,bands=bands,T_inside=contains,qualifies=ok,failed_conditions=fails,likelihood_ratio=dict(estimate=ke/e if e else ('INF' if ke else None),conservative_exact95=[kl/ah if ah else 'INF',kh/al if al else 'INF'],method='P(E|same-source K0)/P(E|arm); simultaneous 97.5% marginal exact intervals; at least95% coverage despite pairing.'))
def finalizer(rs,status=None,confirmation=None):
 out={};confirmation=confirmation or []
 for scope in ('all','en','fi'):
  rr=[r for r in rs if scope=='all' or r['language']==scope];cc=[r for r in confirmation if scope=='all' or r['language']==scope]
  comparisons=[v for a in ORDER if not a.endswith('_K0') and (v:=compare_arm(rr,a))]
  candidates=[v for v in comparisons if v['arm'] in CANDIDATES];good=[v['arm'] for v in candidates if v['qualifies']]
  conf=[v for a in good if (v:=compare_arm(cc,a,True))];confirmed=[v['arm'] for v in conf if v['qualifies']]
  if status in ('FAILED_CONTROL','UNPOWERED'):verdict=status;winner=None
  elif any(a.startswith('S0_') for a in confirmed):verdict='REPAIRED_MECHANISM';winner=next(a for a in CANDIDATES if a in confirmed and a.startswith('S0_'))
  elif 'S3_R_6_3' in confirmed:verdict='REPAIRED_SOURCE';winner='S3_R_6_3'
  elif good:verdict='UNCONFIRMED';winner=None
  elif candidates and all(v['E_below_K0']['p']<.01 for v in candidates):verdict='NOT_REPAIRED';winner=None
  else:verdict='INCONCLUSIVE';winner=None
  out[scope]=dict(verdict=verdict,winner=winner,qualifying=good,confirmed=confirmed,comparisons=comparisons,confirmations=conf,weights=WEIGHTS.get(verdict,{}),opens701=winner,failed_conditions={v['arm']:v['failed_conditions'] for v in candidates},available_candidates=[v['arm'] for v in candidates])
 return out

def markdown(z):
 out=['|Scope|Verdict|Qualifying|Confirmed|Weights|','|---|---|---|---|---|']
 for s in ('all','en','fi'):
  v=z[s];out.append('|'+ '|'.join(map(str,[s,v['verdict'],','.join(v['qualifying']) or 'none',','.join(v['confirmed']) or 'none',v['weights']]))+'|')
 out+=['','|Scope|Arm|E / K0 E|Corner p|E below K0 p|T in bands R/J/M|K0:arm E ratio (95%)|','|---|---|---|---:|---:|---|---|']
 for s in ('all','en','fi'):
  for v in z[s]['comparisons']:
   lr=v['likelihood_ratio'];out.append('|'+ '|'.join(map(str,[s,v['arm'],f"{v['E']} / {v['K0_E']} ({v['n']})",v['corner_test']['p'],v['E_below_K0']['p'],'/'.join(str(v['T_inside'][f]) for f in ('R','J','M')),f"{lr['estimate']} {lr['conservative_exact95']}"]))+'|')
 return '\n'.join(out)+'\n'

def fixture(kind):
 rs=[]
 for t in range(512):
  for a in ORDER:
   base=a.endswith('_K0');chosen=(kind in ('mechanism','unconfirmed','both') and a=='S0_R_8_1') or(kind in ('source','both') and a=='S3_R_6_3')
   e=t< (32 if base and kind=='below' else 4 if base else 16 if chosen else 0)
   corner=t<(40 if base else 400);coords=([360,110,250],[368,121,247],[368,106,262])[t%3]
   rs.append(dict(id=a,trial=t,language='en' if t%2==0 else 'fi',E=e,group_corner=corner,R=363 if e else coords[0],J=111 if e else coords[1],M=252 if e else coords[2]))
 return rs

def controls():
 clock('stage3_controls_before');cases=[]
 for kind,expected,status,confirm in [('mechanism','REPAIRED_MECHANISM',None,True),('source','REPAIRED_SOURCE',None,True),('both','REPAIRED_MECHANISM',None,True),('unconfirmed','UNCONFIRMED',None,False),('below','NOT_REPAIRED',None,False),('zero','INCONCLUSIVE',None,False),('mechanism','FAILED_CONTROL','FAILED_CONTROL',True),('mechanism','UNPOWERED','UNPOWERED',True)]:
  rr=json.loads(json.dumps(fixture(kind),sort_keys=True));cc=rr if confirm else [];z=finalizer(rr,status,cc);assert all(v['verdict']==expected for v in z.values()),(kind,z)
  rendered=markdown(z);assert finalizer(list(reversed(rr)),status,list(reversed(cc)))==z
  assert markdown(finalizer(json.loads(json.dumps(rr,sort_keys=True)),status,cc))==rendered
  cases.append(dict(kind=kind,expected=expected,status=status,confirmation=confirm,rendered=rendered))
 for n in range(21):
  for w in range(n+1):assert abs((sum(math.comb(n,k) for k in range(w,n+1))/2**n if n else 1)-(float(binom.sf(w-1,n,.5)) if n else 1))<1e-13
 assert paired([False]*8,[False]*8)['p']==1 and paired([True]*8,[True]*8)['zero_discordance']
 save('FINALIZER_CONTROLS.json',cases);save('CONTROLS.json',dict(status='PASS',serialized_verdict_cases=len(cases),branches=7,mechanism_precedence=True,zero_ties_explicit=True,exact_tails=231,stage3_logic_repairs=0,formatting_repairs=0));clock('stage3_controls_checkpoint')

if __name__=='__main__':controls()
