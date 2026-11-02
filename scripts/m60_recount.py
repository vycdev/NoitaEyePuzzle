"""Independent physical mechanisms, pattern observer, scalar rank and full census."""
from m60_common import *
import itertools,ctypes as C,subprocess
import numpy as np
# No m60_models, m60_screen, m60_search, m60_frame or production native imports.

def digits(n,base,width):
 out=[]
 for _ in range(width):out.insert(0,n%base);n//=base
 return out

def lexperm(rank,n):
 unused=list(range(n));out=[]
 for j in range(n,0,-1):q,rank=divmod(rank,math.factorial(j-1));out.append(unused.pop(q))
 return out
PARTS=sorted(p for p in itertools.product(range(5),repeat=5) if p[0]==0 and all(p[i]<=max(p[:i])+1 for i in range(1,5)))
GAS=sorted(tuple(int(i in c) for i in range(9)) for c in itertools.combinations(range(9),4))

def physical(m,key,packet):
 out=[]
 for body in packet:
  p=82;ys=[]
  if m=='C3':state=[(key[2]*j+key[3])%3 for j in range(27)]
  elif m in ['N1','N3','N4','N7','E2']:state=digits(key[0],{'N1':2,'N3':4,'N4':2,'N7':5,'E2':27}[m],{'N1':4,'N3':3,'N4':7,'N7':2,'E2':2}[m])
  elif m=='N2':state=list(GAS[key[0]])
  elif m=='N5':state=lexperm(key[0],6)
  elif m=='N6':state=list(PARTS[key[0]])
  elif m=='E4':state=[[u for u in range(1,27) if u%3][key[0]//729],key[0]//27%27,key[0]%27]
  elif m=='E5':state=[key[0]//3,key[0]%3]
  else:state=key[0]
  for a in body:
   b=a if m=='E4' else (a+key[1])%27
   if m=='C3':
    counters=state;order=[]
    for value in [0,1,2]:order.extend(j for j in range(27) if counters[j]==value)
    selected=(key[0]*a+key[1])%27;rank=order.index(selected)
    z=sum(j*counters[j] for j in range(27));r=(3*rank+counters[selected]+z)%82
    p=r if r<p else r+1
    state=counters.copy();state[selected]=(state[selected]+1)%3;neighbor=(selected+1)%27;state[neighbor]=(state[neighbor]+2)%3
   else:
    if m=='N1':
     H=sum(v*(1<<j) for j,v in enumerate(state));state[b%4]+=1+b//4
     # Reverse toppling order is valid by abelian stabilization, and independent
     # of production's lowest-site rule.
     while any(v>1 for v in state):
      j=max(i for i,v in enumerate(state) if v>1);state[j]-=2
      for q in [j-1,j+1]:
       if 0<=q<4:state[q]+=1
    elif m=='N2':
     H=sum(i+1 for i,v in enumerate(state) if v);occupied={i for i,v in enumerate(state) if v};moved={(i+1)%9 if (i+1)%9 not in occupied else i for i in occupied};x=[int(i in moved) for i in range(9)];i=b%9;j=b//9+3;x[i],x[j]=x[j],x[i];state=x
    elif m=='N3':
     H=state[0]+4*state[1]+16*state[2];ds=[b%3,b//3%3,b//9];state=[3 if r==d else d for r,d in zip(state,ds)]
    elif m=='N4':
     H=sum(v*2**i for i,v in enumerate(state))%82;q=b%7+1;flipped=[1-state[q-1-i] for i in range(q)]+state[q:];rot=1+b//7;state=[flipped[(j+rot)%7] for j in range(7)]
    elif m=='N5':
     H=sum((i+1)*v for i,v in enumerate(state))%82
     for digit in [b%3,b//3%3,b//9]:
      z=state.index(0);r,c=divmod(z,3);neighbor=[]
      for rr,cc in [(r-1,c),(r+1,c),(r,c-1),(r,c+1)]:
       if 0<=rr<2 and 0<=cc<3:neighbor.append(rr*3+cc)
      neighbor.sort();j=neighbor[digit%len(neighbor)];state[z]=state[j];state[j]=0
    elif m=='N6':
     H=PARTS.index(tuple(state));blocks=[{i for i,v in enumerate(state) if v==q} for q in sorted(set(state))];i=b%5;j=(i+1+b//5)%5;I=next(q for q,g in enumerate(blocks) if i in g);J=next(q for q,g in enumerate(blocks) if j in g)
     if I==J:blocks[I].remove(i);blocks.append({i})
     else:blocks[I]|=blocks[J];blocks[J]=set()
     blocks=[{(v+b//5)%5 for v in g} for g in blocks if g];blocks.sort(key=min);state=[next(q for q,g in enumerate(blocks) if v in g) for v in range(5)]
    elif m=='N7':
     x,y=state;H=x*5+y;x=min(4,x+b%3);y=min(4,y+(b//3)%3)
     if x+y>=5:
      while x and y:x-=1;y-=1
     if b>=18:y=max(0,y-1)
     elif b>=9:x=max(0,x-1)
     state=[x,y]
    elif m=='E1':H=state;state=b
    elif m=='E2':H=(state[0]+27*state[1])%82;state=[b,state[0]]
    elif m=='E3':H=(state//3)*7+state%3;state=b
    elif m=='E4':
     u,v,r=state;value=u*a+v+r;H=r;B=value%27;state=[u,v,value//27]
    elif m=='E5':
     r,j=state;H=r+27*j;state=[b,(j+1)%3 if b==r else 0]
    else:raise ValueError(m)
    delta=1+(3*(B if m=='E4' else b)+H)%82
    if m=='E2':delta=next(z for z in range(1,83) if z*delta%83==1)
    p=(p+delta)%83
   ys.append((key[-2]*p+key[-1])%83)
  out.append(ys)
 return out

def isomorphic(a,b):
 f={};g={}
 for x,y in zip(a,b):
  if (x in f and f[x]!=y) or (y in g and g[y]!=x):return False
  f[x]=y;g[y]=x
 return True

def direct_passages(ct,pairs):
 strong=equal=0
 for b,s,c,t,n in pairs:
  ss=ee=False
  for length in range(25,35):
   for k in range(35-length):
    x=ct[b][s+k:s+k+length];y=ct[c][t+k:t+k+length]
    if isomorphic(x,y):
     ee=True
     if length-len(collections.Counter(x))>=3 and 4*sum(a==b for a,b in zip(x,y))<=length:ss=True
  strong+=ss;equal+=ee
 return strong,equal

def screen_recount():
 checkpoint('stage5_before_independent_screen_recount');start=time.monotonic();saved=read(G/'screen_details.json');screen=read(R/'SCREEN.json');rows=[]
 pairs=[]
 for bodies,starts in [([0,1,2],[45,48,51]),([3,4,5,6,7,8],[42,44,46,48,50,52])]:
  for i in range(len(bodies)):
   for j in range(i+1,len(bodies)):pairs.append([bodies[i],starts[i],bodies[j],starts[j],34])
 for result in saved:
  m=result['model'];ss=eq=ds=0;support=set();entropy_error=0
  for r in result['rows']:
   ct=physical(m,r['key'],r['plaintext']);assert ct==r['ciphertext'],('independent_cipher',m,r['index'])
   s,e=direct_passages(ct,pairs);ss+=s;eq+=e
   assert s==r['strong_pairs'] and e==r['equality_pairs']
   ds+=sum(x==y for body in ct for x,y in zip(body,body[1:]));support|={(y-x)%83 for body in ct for x,y in zip(body,body[1:])}
   counts=collections.Counter(flatten(ct));H=math.fsum(-v/1027*math.log2(v/1027) for v in counts.values());entropy_error=max(entropy_error,abs(H-r['metrics']['entropy']))
   ioc=83*sum(v*(v-1) for v in counts.values())/(1027*1026);assert abs(ioc-r['metrics']['pooled_normalized_ioc'])<1e-12
  for d,w in result['difference_witnesses'].items():
   x=physical(m,w['key'],[w['source_prefix']])[0];assert (x[-1]-x[-2])%83==int(d)
  assert set(map(int,result['difference_witnesses']))==set(range(1,83))
  old=next(x for x in screen['models'] if x['model']==m);label='MAP_POOR' if ds or ss==0 else 'SCREEN_SURVIVES'
  assert (label,ss,eq,len(support))==(old['label'],old['repeat_rich'],old['equality_pairs'],old['observed_difference_union'])
  rows.append(dict(model=m,label=label,repeat_rich=ss,equality_pairs=eq,doubles=ds,independent_emission_difference_witnesses=82,permitted_difference_coverage=82,screen_packets=16,max_entropy_error=entropy_error,independent_physical_replays=True))
 rank=sorted([r for r in screen['models'] if next(x['label'] for x in rows if x['model']==r['model'])=='SCREEN_SURVIVES'],key=lambda r:(-r['repeat_rich'],r['key_domain'],r['model']))
 assert [r['model'] for r in rank[:3]]==screen['pilot_selected']
 write(R/'SCREEN_RECOUNT.json',dict(pass_recount=True,rows=rows,selected=screen['pilot_selected'],seconds=time.monotonic()-start,independence='No production encoder/state table/observer imports; abelian sandpile reverse stabilization, set-based gas/partition states, factoradic vacancy initialization, literal bijection observer. Same author and shared frozen mathematical definitions.'))
 charge('stage5_screen_recount',time.monotonic()-start);checkpoint('stage5_screen_recount_complete',models=13)

REC=None
def recensus(packet,pairs):
 global REC
 from m60_readability import model as lm_model,independent_features
 if REC is None:
  REC=C.CDLL(str(G/'recount60.dylib'));p=C.c_void_p;REC.recount60.argtypes=[C.c_int,p,p,C.c_int,p,C.c_double,p,C.c_int,p,p,p,C.c_int,C.c_double,p]
 arr=lambda x,d=np.int32:np.ascontiguousarray(x,dtype=d)
 xs=arr(flatten(packet['ciphertext']));ll=arr(list(map(len,packet['ciphertext'])));sp=arr(flatten(pairs));lm=lm_model();n=len(xs);cap=10000
 keys=np.zeros((cap,4),np.int32);pts=np.zeros((cap,n),np.int32);scores=np.zeros(cap);stats=np.zeros(12,np.uint64)
 begin=time.monotonic();num=REC.recount60(int(packet['model'][1]),xs.ctypes.data,ll.ctypes.data,len(ll),lm['lp'].ctypes.data,lm['base']['ngram_floor'],sp.ctypes.data,len(pairs),keys.ctypes.data,pts.ctypes.data,scores.ctypes.data,cap,120,stats.ctypes.data)
 assert num>=0 and not stats[5] and not stats[6]
 candidates=[]
 for j in range(num):
  pp=split(pts[j].tolist());f=independent_features(pp);assert abs(f['score']-scores[j])<1e-7
  candidates.append(dict(key=keys[j].tolist(),plaintext=pp,features=f))
 accepted=[c for c in candidates if c['features']['accepted_v3']];best=min(accepted,key=lambda c:(-c['features']['score'],c['key'])) if accepted else None
 return dict(stats=stats.tolist(),candidates=candidates,accepted=accepted,best=best,seconds=time.monotonic()-begin)

def recount_campaign(cohort):
 checkpoint(f'stage5_before_{cohort.lower()}_independent_census');start=time.monotonic()
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m60_recount_native.cpp'),'-o',str(G/'recount60.dylib')],check=True,timeout=60)
 fr=read(R/f'{cohort}_FREEZE.json');seal=read(R/f'{cohort}_OUTPUT_SEAL.json');assert seal['before_any_answer_reveal']
 manifest=read(R/f'{cohort}_INPUT_COMMITMENT.json');result=read(R/f'{cohort}_RESULT.json');rows=[];maxerr=0
 for row in manifest['inputs']:
  name=row['label'];ip=G/'inputs'/f'{name}.json';op=G/'outputs'/f'{name}.json';packet=read(ip);out=read(op);assert sha(ip)==row['input_sha256'] and sha(op)==next(x['sha256'] for x in seal['rows'] if x['label']==name)
  r=recensus(packet,row['report_pairs']);names=['named_domain_covered','inverse_trials','full_legal','ngram_rejected','ngram_passed','time_cap','capacity_cap','legal_xor64','legal_sum64','internal_streams','repeated_plaintext_agreement_keys','reserved']
  assert [out['stats'][k] for k in names]==r['stats'],(name,'complete_count/fingerprint')
  actual=sorted((tuple(c['key']),digest(c['plaintext'])) for c in out['candidates']);wanted=sorted((tuple(c['key']),digest(c['plaintext'])) for c in r['candidates']);assert actual==wanted
  aa=sorted((tuple(out['candidates'][i]['key']),digest(out['candidates'][i]['plaintext'])) for i in out['accepted_indices']);bb=sorted((tuple(c['key']),digest(c['plaintext'])) for c in r['accepted']);assert aa==bb
  chosen=out['candidates'][out['selected']] if out['selected'] is not None else None;assert (chosen is None)==(r['best'] is None)
  if chosen:assert chosen['key']==r['best']['key'] and chosen['plaintext']==r['best']['plaintext']
  for c in r['accepted']:
   assert physical(packet['model'],c['key'],c['plaintext'])==packet['ciphertext']
   old=next(x for x in out['candidates'] if x['key']==c['key'])
   for k in c['features']:
    if isinstance(c['features'][k],(int,float)):maxerr=max(maxerr,abs(c['features'][k]-old['features'][k]))
  rr=dict(label=name,full_legal=r['stats'][2],ngram_pass=r['stats'][4],readable=len(r['accepted']),complete_counts_and_two_fingerprints_agree=True,exact_ngram_key_text_set_agrees=True,all_admitted_independently_reencrypted=True,seconds=r['seconds'])
  if name.endswith('PLANT'):
   label=name[:-6];answer=read(G/'answers'/f'{label}.json');true=answer['plaintext'];correct=0
   if r['best']:
    recovered=r['best'];correct=sum(x==y for a,b in zip(true,recovered['plaintext']) for x,y in zip(a,b));assert physical(packet['model'],answer['key'],true)==packet['ciphertext']
    assert physical(packet['model'],recovered['key'],recovered['plaintext'])==packet['ciphertext']
   old=next(x for x in result['rows'] if x['model']==packet['model'] and x['kind']=='PLANT' and x['index']==int(name.split('_')[-2]));assert correct==old['correct'];rr['correct']=correct
  rows.append(rr)
 # Re-certify actual outputs, including histogram/opening/fork, detected spans,
 # explicit planted strong windows, and nonidentity. Do not trust JSON booleans.
 certs=read(R/f'{cohort}_NULL_CERTIFICATES.json')['rows']
 for cert in certs:
  label=cert['label'];parent=read(G/'inputs'/f'{label}_PLANT.json')['ciphertext'];child=read(G/'inputs'/f'{label}_NULL.json')['ciphertext'];validate_framing(parent);validate_framing(child)
  for b in range(9):
   assert collections.Counter(parent[b])==collections.Counter(child[b]);assert parent[b][:OPEN[b]+1]==child[b][:OPEN[b]+1];assert all(x!=y for x,y in zip(child[b],child[b][1:]))
  assert parent!=child
  for h in cert.get('witnesses',[]):
   i,j=h['body_pair'];s,t=h['starts'];n=h['length'];a=child[i][s:s+n];b=child[j][t:t+n];assert isomorphic(a,b);assert n-len(set(a))==h['repeat_strength'] and sum(x==y for x,y in zip(a,b))==h['literal']
  pairs=next(x['report_pairs'] for x in manifest['inputs'] if x['label']==label+'_PLANT')
  # Check each exact old strong subwindow literally; new accidental spans allowed.
  if not cert['fallback_K927']:
   for b,s,c,t,n in pairs:
    for length in range(25,35):
     for k in range(35-length):
      a=parent[b][s+k:s+k+length];z=parent[c][t+k:t+k+length]
      if isomorphic(a,z) and length-len(set(a))>=3 and 4*sum(x==y for x,y in zip(a,z))<=length:
       x=child[b][s+k:s+k+length];y=child[c][t+k:t+k+length];assert isomorphic(x,y) and len(set(x))==len(set(a)) and sum(u==v for u,v in zip(x,y))==sum(u==v for u,v in zip(a,z))
 write(R/f'{cohort}_RECOUNT.json',dict(pass_recount=True,rows=rows,maximum_feature_difference=maxerr,all_null_invariants_independently_certified=True,all_decisions_agree=True,summaries=result['summaries'],seconds=time.monotonic()-start,independence='Separate scalar modular inverse census, reversed key-loop order, no production state/emission/transition table import. Complete legal counts plus two64bit fingerprints, exact comparison of ALL ngram-pass key/text sets, scalar v3 and physical re-encryption. Fingerprints are compact probabilistic audits of full legal sets, not mathematical set-identity proofs.'))
 charge(f'stage5_{cohort.lower()}_full_recount',time.monotonic()-start);checkpoint(f'stage5_{cohort.lower()}_independent_recount_complete',calls=len(rows))

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['screen','pilot','gate']);a=p.parse_args()
 if a.stage=='screen':screen_recount()
 else:recount_campaign(a.stage.upper())
