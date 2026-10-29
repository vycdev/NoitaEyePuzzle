#!/Users/vycdev/eyeloop/venv/bin/python
import os,json,hashlib,itertools,collections,math,sys,datetime
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
P='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/'
OUT='results/q4_ts4_fixed_key_moments_20261029/'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def dump(name,x):
 with open(OUT+name,'w') as f:json.dump(x,f,indent=2);f.write('\n')
def stamp(s):
 with open(OUT+'CLOCK.txt','a') as f:f.write(datetime.datetime.now(datetime.timezone.utc).isoformat()+' '+s+'\n')
def comp(a,b):return [a[x] for x in b]
def inv(a):
 z=[0]*len(a)
 for i,x in enumerate(a):z[x]=i
 return z
def state(k):return [k['deck'][:],[],None,0]
def tick(k,s,a):
 d,h,last,g=s; sites=k['read'][:]
 if k['id']=='TS4':
  for x in h:sites=[k['fast'][x][p] for p in sites]
 if last is not None and d.index(last) in sites:
  i=d.index(last);j=next(j for j in range(83) if j not in sites and d[j]!=last);d[i],d[j]=d[j],d[i];g+=1
 c=d[sites[a]];d=[d[i] for i in k['actions'][a]]
 return [d,(h+[a])[-4:],c,g],c
def physical(k,seq):
 pos=inv(k['deck']); hist=[];last=None;guards=0;output=[]
 inverses=[inv(a) for a in k['actions']]
 for a in seq:
  sites=k['read'][:]
  if k['id']=='TS4':
   for x in hist:sites=[k['fast'][x][s] for s in sites]
  if last is not None and pos[last] in sites:
   p=pos[last];j=next(j for j in range(83) if j not in sites);other=pos.index(j);pos[last],pos[other]=j,p;guards+=1
  c=pos.index(sites[a]);output.append(c);pos=[inverses[a][p] for p in pos];hist=(hist+[a])[-4:];last=c
 return output,guards
def simulate(k,seq):
 s=state(k);o=[]
 for a in seq:s,c=tick(k,s,a);o.append(c)
 return o,s

def delta(d,e):return comp(inv(d),e)
def matrix(k,letters,n=64):
 a,b=0,len(k['read'])-1;d,_=tick(k,state(k),a);e,_=tick(k,state(k),b);D=delta(d[0],e[0]);v=[float(D[i]==i) for i in range(83)];out=[]
 for t in range(n):
  out.append(sum(v[k['read'][q]] for q in letters)/len(letters));v=[sum(v[k['actions'][q][i]] for q in letters)/len(letters) for i in range(83)]
 return out,D

def binary(k,verify=False):
 A=len(k['read']); counts=[0]*8;gs=[0,0];hist=collections.Counter(); witnesses={};witness=None
 for bits in itertools.product((0,A-1),repeat=8):
  s,c=tick(k,state(k),0);t,d=tick(k,state(k),A-1);left=[c];right=[d]
  for j,a in enumerate(bits):
   # Identical relative permutation does not identify history-dependent reward.
   D=tuple(delta(s[0],t[0])); sig=(j,D,a);ss,co=tick(k,[s[0][:],s[1][:],s[2],s[3]],a);tt,do=tick(k,[t[0][:],t[1][:],t[2],t[3]],a)
   val=int(co==do)
   if sig in witnesses and witnesses[sig]['equal']!=val and witness is None:
    witness={'first':witnesses[sig], 'second':{'prefix':list(bits[:j]),'equal':val,'histories':[s[1],t[1]],'last':[s[2],t[2]],'guards':[s[3],t[3]],'letter':a},'delta':list(D),'lag':j+1}
   else:witnesses.setdefault(sig,{'prefix':list(bits[:j]),'equal':val,'histories':[s[1][:],t[1][:]],'last':[s[2],t[2]],'guards':[s[3],t[3]],'letter':a})
   s,t=ss,tt;left.append(co);right.append(do);counts[j]+=val
  gs[0]+=s[3];gs[1]+=t[3];hist[str((tuple(s[1]),tuple(t[1])))]+=1
  if verify:
   assert physical(k,(0,)+bits)==(left,s[3]);assert physical(k,(A-1,)+bits)==(right,t[3])
 return {'means':[x/256 for x in counts],'guards':gs,'terminal_history_classes':len(hist),'terminal_history_counts':dict(hist),'witness':witness}
def paths(k):
 A=len(k['read']); letters=range(A);m,D=matrix(k,list(letters),3);counts=[0]*3;den=[0]*3
 for seq in itertools.product(letters,repeat=3):
  s,_=tick(k,state(k),0);t,_=tick(k,state(k),A-1)
  for j,q in enumerate(seq):
   # check Delta law before action, and conjugation after
   before=delta(s[0],t[0]);s,c=tick(k,s,q);t,d=tick(k,t,q);after=delta(s[0],t[0]);u=k['actions'][q];assert after==comp(inv(u),comp(before,u));assert (c==d)==(before[k['read'][q]]==k['read'][q]);counts[j]+=c==d;den[j]+=1
 return max(abs(m[i]-counts[i]/den[i]) for i in range(3))
def lag(q):
 c=[0]*64;n=[0]*64;eq=[0]*64;neq=[0]*64;ce=[0]*64;cn=[0]*64
 for i in range(9):
  for j in range(i):
   a,b=q['S'][i],q['S'][j];pa,pb=q['pt'][i],q['pt'][j];end=min(len(a),len(b));f=next((x for x in range(end) if a[x]!=b[x]),end)
   if not 0<f<end:continue
   for x in range(f+1,min(end,f+65)):
    z=x-f-1;n[z]+=1;c[z]+=a[x]==b[x]
    if pa[x]==pb[x]:eq[z]+=1;ce[z]+=a[x]==b[x]
    else:neq[z]+=1;cn[z]+=a[x]==b[x]
 return c,n,eq,neq,ce,cn
def bins(v):return [sum(v[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
def records(stage,model):
 for line in open(P+'generated/'+stage+'_packets.jsonl'):
  q=json.loads(line)
  if q['id']==model and not q['control']:yield q
def identifier(q):return {'stage':q['stage'],'model':q['id'],'trial':q['trial'],'language':q['language'],'book':q['book'],'source_hash':q['source_hash'],'key_hash':q['key_hash']}
def selection(stage,model):
 r=[];counts=collections.Counter()
 for q in records(stage,model):
  lang=q['language']
  if counts[lang]<8:r.append(q);counts[lang]+=1
 return r

def pilot():
 stamp('begin capability pilot');man=json.load(open(P+'GENERATED_MANIFEST.json'));files=['screen_packets.jsonl','screen_scores.jsonl','confirm_packets.jsonl','confirm_scores.jsonl'];auth={}
 for f in files:
  path=P+'generated/'+f;pin=next(x for x in man['files'] if x['path'].endswith('/'+f));auth[f]=sha(path);assert auth[f]==pin['sha256'] and os.path.getsize(path)==pin['bytes']
 assert sha(P+'protocol.json')==open(P+'protocol.sha256').read().strip()
 hand=json.load(open(P+'HAND_TS4.json'));o,s=simulate(hand['key'],hand['input']);assert o==hand['output'] and s[3]==hand['guards'];assert physical(hand['key'],hand['input'])==(o,s[3])
 qs=selection('screen','Q4');ts=selection('confirm','TS4');assert len(qs)==len(ts)==16
 for q in [qs[0],ts[0]]:
  for pt,ct in zip(q['pt'],q['S']):assert simulate(q['key'],pt)[0]==ct and physical(q['key'],pt)[0]==ct
 # fixed hand examples verify composition and noncommuting inversion
 x=[1,2,0,3];y=[0,2,3,1];assert comp(x,y)!=comp(y,x);assert comp(inv(x),comp(x,y))==y
 k=qs[0]['key'];m,D=matrix(k,[0,len(k['read'])-1],8);binarymeans=binary(k,True)['means'];err=max(abs(a-b) for a,b in zip(m,binarymeans));assert err<=1e-12
 alt=matrix(qs[1]['key'],[0,len(qs[1]['key']['read'])-1],8)[0];assert m!=alt
 dump('PILOT.json',{'authenticated':auth,'protocol':sha(P+'protocol.json'),'selected_q4':[identifier(q) for q in qs],'selected_ts4':[identifier(q) for q in ts],'hand_ts4_pass':True,'saved_pilot_pass':True,'binary_enumeration_error':err,'two_fixed_keys_different_profiles':True,'composition_hand_pass':True})
 stamp('capability pilot passed; code and deterministic selector sealed before main')
def main():
 stamp('begin main');qs=selection('screen','Q4');ts=selection('confirm','TS4');out={'q4':[],'ts4':[]};err=0
 for i,q in enumerate(qs):
  k=q['key'];A=len(k['read']);uniform,D=matrix(k,list(range(A)));two,_=matrix(k,[0,A-1]);b=binary(k,i<2);assert max(abs(x-y) for x,y in zip(two,b['means']))<1e-12
  support=[i for i,x in enumerate(D) if x!=i];out['q4'].append({'identity':identifier(q),'uniform':uniform,'uniform_bins':[sum(uniform[a:b])/(b-a) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]],'expected32':sum(uniform[:32]),'binary':two,'binary_bins':[sum(two[a:b])/(b-a) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]],'binary_expected32':sum(two[:32]),'support':len(support),'reader_overlap':len(set(support)&set(k['read'])),'binary_enumeration':b['means']})
  err=max(err,paths(k))
 for i,q in enumerate(ts):
  b=binary(q['key'],i<2);out['ts4'].append({'identity':identifier(q),**b})
 dump('LAWS.json',out);stamp('main laws complete');
 # selected saved messages replay independently; recount entire original cohorts
 empirical={};selected={(q['stage'],q['id'],q['trial']) for q in qs+ts};replay=0;discrepancies=0
 for stage,model in [('screen','Q4'),('confirm','TS4')]:
  sums=[[0]*64 for _ in range(6)];rows=[]
  score={(z['id'],z['trial'],z['control']):z for z in map(json.loads,open(P+'generated/'+stage+'_scores.jsonl'))}
  for q in records(stage,model):
   vals=lag(q);z=score[(model,q['trial'],False)];discrepancies+=int(vals[0]!=z['lag_counts'] or vals[1]!=z['opportunities'] or sum(vals[0][:32])!=z['S2'] or (sum(vals[0][:8])/sum(vals[0][:32]) if sum(vals[0][:32]) else None)!=z['E8'])
   for dst,src in zip(sums,vals):
    for j,x in enumerate(src):dst[j]+=x
   rows.append({'identity':identifier(q),'bins':bins(vals[0]),'opportunities':bins(vals[1]),'equal_opportunities':bins(vals[2]),'unequal_opportunities':bins(vals[3]),'equal_returns':bins(vals[4]),'unequal_returns':bins(vals[5]),'S2':sum(vals[0][:32]),'E8':z['E8']})
   if (stage,model,q['trial']) in selected:
    for pt,ct,tr in zip(q['pt'],q['S'],q['trace']):
     o,s=simulate(q['key'],pt);p,g=physical(q['key'],pt);assert o==p==ct and s[3]==g==tr['guards'];replay+=1
  empirical[model]={'n':len(rows),'counts':bins(sums[0]),'opportunities':bins(sums[1]),'equal_opportunities':bins(sums[2]),'unequal_opportunities':bins(sums[3]),'equal_returns':bins(sums[4]),'unequal_returns':bins(sums[5]),'rows':rows}
 dump('EMPIRICAL.json',empirical);dump('VALIDATION.json',{'full_alphabet_exhaustive_max_error':err,'saved_lag_score_discrepancies':discrepancies,'selected_messages_physically_replayed':replay,'all_256_words_independent_keys_per_model':2,'q4_binary_all_16_keys':True});stamp('independent validation complete')
if __name__=='__main__':
 {'pilot':pilot,'main':main}[sys.argv[1]]()
