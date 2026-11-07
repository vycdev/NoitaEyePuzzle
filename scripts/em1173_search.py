"""Legal hard keys scored by exact forward likelihood; proposals never clamp."""
from em1173_common import *
from em1173_linear import equations,rref
import numpy as np

def vec(key):
 r=[(28*d-a)%83 for a,d in enumerate(key['shifts'])];y=[0]*83
 for x,g in enumerate(key['reset']):y[g]=28*x%83
 return r+y

def key_of(v):
 r=v[:27];y=v[27:];reset=[0]*83
 for g,x in enumerate(y):reset[3*x%83]=g
 return dict(n=83,A=27,model='M1',bank=bank(),reset=reset,shifts=[3*(a+r[a])%83 for a in range(27)])

def likelihood(spec,v,lm,pi):
 r=v[:27];y=v[27:];ll=0.;text=[];prefix=0;crib=spec.get('crib',[[] for _ in spec['ciphertext']])
 for j,row in enumerate(spec['ciphertext']):
  pt=[];a=y[row[0]]
  for t,g in enumerate(row):
   if t:a=(y[g]-y[row[t-1]]-r[pt[-1]])%83
   if a>=27 or (t<len(crib[j]) and crib[j][t] is not None and a!=crib[j][t]):return None,text+[pt],prefix
   ll+=math.log(pi[a] if not t else lm[pt[-1],a]);pt.append(a);prefix+=1
  text.append(pt)
 return ll,text,prefix

def native(spec,linear,engine,seconds,tag,true_key=None):
 seed=spec.get('search_seed',1173000000)+engine;rng=random.Random(seed);starts=[]
 if true_key:starts=[vec(true_key)]
 elif engine==1:starts=linear['solutions'][:]
 if not starts:
  forced={int(k)-27:v for k,v in linear['forced'].items() if int(k)>=27};unused=[x for x in range(83) if x not in forced.values()]
  for _ in range(4):
   rng.shuffle(unused);y=[-1]*83
   for g,x in forced.items():y[g]=x
   it=iter(unused);y=[next(it) if x<0 else x for x in y];starts.append([rng.randrange(1,57) for a in range(27)]+y)
 table=np.load(G/'lm.npz');lm=table['lm'];pi=table['pi']
 if spec.get('uniform_lm'):lm=np.full((27,27),1/27);pi=np.full(27,1/27)
 cr=spec.get('crib',[[] for _ in spec['ciphertext']]);forced=[linear['forced'].get(str(27+g),-1) for g in range(83)];ip=G/f'inputs/{tag}.native';op=G/f'outputs/{tag}.native.json'
 with ip.open('w') as f:
  def row(xs):f.write(' '.join(map(str,xs))+'\n')
  row([seconds,seed,engine,len(starts),int(true_key is not None)]);row([len(spec['ciphertext'])])
  for j,ct in enumerate(spec['ciphertext']):row([len(ct)]);row(ct);row([cr[j][t] if t<len(cr[j]) and cr[j][t] is not None else -1 for t in range(len(ct))])
  row(pi);row(lm.ravel())
  for v in starts:row(v[:27]);row(v[27:])
  row(forced);row([len(linear['pivots']),len(linear['free'])])
  for v in linear['rref']:row(v)
  row(linear['pivots']);row(linear['free'])
 mon=child('scripts/em1173_native.py',[ip,op],seconds+10,tag)
 if mon['reason']!='EXIT':return dict(engine='S'+str(engine),status='CAPPED',monitor=mon)
 out=read(op);v=out['r']+out['y'];ll,pt,pre=likelihood(spec,v,lm,pi);assert (ll is None)==out['zero_mass'];assert ll is None or abs(ll-out['log_likelihood'])<1e-4
 key=key_of(v);full=[(pt[j][:]+[-1]*len(ct))[:len(ct)] if j<len(pt) else [-1]*len(ct) for j,ct in enumerate(spec['ciphertext'])]
 return out|dict(status='PROPOSAL',engine='S'+str(engine),key=key,plaintext=full,log_likelihood=ll,monitor=mon,moves_per_second=out['moves']/out['seconds'],whole_packet_reencrypted=False if ll is None else verify(key,pt,spec['ciphertext'],cr))

def exact_call(spec,cap,tag):
 ip=G/f'inputs/{tag}.cert.json';write(ip,spec|dict(seconds=max(.01,cap-2)));mon=child('scripts/em1173_cert.py',[ip,tag],cap,tag);op=G/f'outputs/{tag}.raw.json'
 if mon['reason']=='EXIT' and op.exists():raw=read(op);out=decode(raw,spec)
 elif mon['reason'] in ('TIME','MEMORY'):out=dict(status='CAPPED',reason=mon['reason']);raw={}
 else:raise RuntimeError((tag,mon))
 write(G/f'outputs/{tag}.certified.json',out);return out,raw,mon

def run(spec,cap,tag,search_seconds=20,linear_seconds=45):
 start=time.monotonic();ip=G/f'inputs/{tag}.json';write(ip,spec);lp=G/f'outputs/{tag}.linear.json'
 mon=child('scripts/em1173_cribcp.py',[ip,tag,linear_seconds,3],linear_seconds+8,tag+'_linear')
 if mon['reason']=='EXIT':linear=read(lp)
 elif mon['reason'] in ('TIME','MEMORY'):
  red,piv=rref(equations(spec));linear=dict(rref=red,pivots=piv,free=[i for i in range(110) if i not in piv],forced={str(p):red[k][-1] for k,p in enumerate(piv) if sum(x!=0 for x in red[k][:-1])==1},solutions=[],status='CAPPED')
 else:raise RuntimeError(mon)
 if linear.get('solutions'):
  tab=np.load(G/'lm.npz');short=dict(ciphertext=[row[:len(spec['crib'][j])] for j,row in enumerate(spec['ciphertext'])],crib=spec['crib'])
  for vector in linear['solutions']:
   sl,st,pr=likelihood(short,vector,tab['lm'],tab['pi']);assert sl is not None and st==spec['crib']
  linear['exact_crib_replay_pass']=True;write(lp,linear)
 candidates=[native(spec,linear,engine,search_seconds,tag+'_S'+str(engine)) for engine in (1,2)];candidates=[p for p in candidates if p['status']=='PROPOSAL'];certs=[];out=dict(status='CAPPED',reason='NoCertifiedProposal')
 candidates.sort(key=lambda p:-(p['log_likelihood'] if p['log_likelihood'] is not None else -1e100))
 # Every final proposal receives soft branch order, including zero-mass keys.
 for i,cand in enumerate(candidates):
  remain=cap-(time.monotonic()-start)-2
  if remain<2:certs.append(dict(engine=cand['engine'],status='CAPPED',reason='CallBudgetExhausted'));continue
  sp={k:v for k,v in spec.items() if k in ('ciphertext','crib','model','n','A','enumerate_keys','supplied_naming')};sp['proposal']=cand
  result,raw,cm=exact_call(sp,remain/(len(candidates)-i),tag+'_cert'+cand['engine']);certs.append(dict(engine=cand['engine'],result=result,monitor=cm))
  if result['status']=='SAT' and out['status']!='SAT':out=result
  elif result['status']=='UNSAT' and out['status']!='SAT':out=result
 output=dict(result=out,candidates=candidates,linear=pin(lp) if lp.exists() else linear,seconds=time.monotonic()-start,certifications=certs);op=G/f'outputs/{tag}.output.json';write(op,output);seal=dict(input=pin(ip),output=pin(op),utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True);write(G/f'outputs/{tag}.seal.json',seal);return output,seal

def diagnostics(out,truth,spec):
 tab=np.load(G/'lm.npz');ll,pt,pre=likelihood(spec,vec(truth['key']),tab['lm'],tab['pi']);assert ll is not None
 result=out['result'];cc=None
 if result['status']=='SAT':verify(result['key'],result['plaintext'],spec['ciphertext'],spec.get('crib'));cc=sum(a==b for a,b in zip(sum(result['plaintext'],[]),sum(truth['plaintext'],[])))
 tv=vec(truth['key']);proposals=[]
 for p in out['candidates']:
  v=vec(p['key']);proposals.append({k:p[k] for k in ('engine','log_likelihood','zero_mass','moves','moves_per_second','zero_mass_evaluations','positive_mass_evaluations','max_prefix_diagnostic','blocks','crib_conditional_blocks')}|dict(correct=sum(a==b for a,b in zip(sum(p['plaintext'],[]),sum(truth['plaintext'],[]))),r_correct=sum(a==b for a,b in zip(v[:27],tv[:27])),naming_correct=sum(a==b for a,b in zip(v[27:],tv[27:])),r_total=27,naming_total=83))
 return dict(status=result['status'],certified_correct=cc,true_log_likelihood=ll,proposals=proposals,success=cc is not None and cc>=1007)
if __name__=='__main__':pass
