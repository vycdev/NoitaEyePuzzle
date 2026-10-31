"""Step760 frozen surface, reducers, fit, gates and sealed-state consumers."""
import sys,os,pathlib,json,hashlib,datetime,time,collections,itertools,math,statistics,copy
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
sys.path.insert(0,str(ROOT/'results/marathon38_20261031'))
import common756 as V
import numpy as np
from scipy.stats import binom,spearmanr,rankdata
L,OPEN,OFF,fork=V.L,V.OPEN,V.OFF,V.fork
N=sum(L);START=datetime.datetime.fromisoformat('2026-10-31T04:43:54+00:00');END=START.timestamp()+10800
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='760000000')
DB=[(1,1),(2,2),(3,4),(5,8),(9,12),(13,32),(33,64)];LB=[(1,8),(9,16),(17,32),(33,64),(65,100000)]
PR=['T_adj','T_near','T_late','T_far'];LABELS=['FAILED_CONTROL','INCOMPLETE','SOURCE_HEAVY','STATISTIC_WEAK','CROSS_BOTH_OUT','CROSS_K0','CROSS_CONTEXT','SOURCE_DEPENDENT','CROSS_NEITHER']
load=V.load;sha=V.sha;objsha=V.objsha;stream=V.stream
BOOT=ROOT/'results/key_selected_return_20261031/boot754.py'
PROSE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/flat_arm_redteam_20261030/generated/main')
MAP=ROOT/'results/map_corner_confirm_20261031/generated/main'
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);txt=json.dumps(x,sort_keys=True,indent=2,allow_nan=False)
 if len(txt.encode())>900000:txt=json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
 p.write_text(txt+'\n')
def clock(stage,delivery=False):
 print('CPU_SECONDS='+str(time.process_time()),flush=True)
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),remaining_seconds=END-now.timestamp())
 with(P/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True);assert now.timestamp()<END-(0 if delivery else 1500),'delivery reserve';return r
def checkpoint(stage,t,**z):save(stage.upper()+'_CHECKPOINT.json',dict(seconds=time.monotonic()-t,**z));clock(stage+'_checkpoint')
def entry():print('760_SCRIPT_ENTERED',flush=True)
# Opening-tree geometry: the smaller absolute clock orients unequal-clock pairs.
GROUPS={t:[tuple(i for i in g if t<L[i])for g in V.node_groups(t)]for t in range(max(L))}
GROUPS={t:[g for g in gs if g]for t,gs in GROUPS.items()}
CANON={OFF[i]+t:OFF[g[0]]+t for t,gs in GROUPS.items()for g in gs for i in g}
RECS=[];ZERO=[]
for t in range(max(L)):
 for d in range(65):
  u=t+d
  if u>=max(L):continue
  pairs=itertools.combinations(GROUPS[t],2)if d==0 else itertools.product(GROUPS[t],GROUPS[u])
  for a,b in pairs:
   i,j=a[0],b[0]
   if set(a)&set(b):continue
   f=fork(i,j);lag=t-f
   if lag<=0:continue
   x,y=OFF[i]+t,OFF[j]+u
   if not d:
    if lag<=64:ZERO.append((i,j,t,lag,a,b))
   else:
    di=next(k for k,(lo,hi)in enumerate(DB)if lo<=d<=hi);li=next(k for k,(lo,hi)in enumerate(LB)if lo<=lag<=hi)
    RECS.append((x,y,di*5+li,di,li,i,j,t,u,f))
R=np.asarray(RECS,dtype=np.int32);X,Y,B=R[:,0],R[:,1],R[:,2]
KEY=np.minimum(X,Y).astype(np.int64)*N+np.maximum(X,Y)
HALF=np.array([int.from_bytes(hashlib.sha256(f'760000000/{x}/{y}'.encode()).digest()[:4],'little')%2 for x,y in zip(X,Y)],dtype=np.int8)
SEL=np.stack([R[:,3]==0,((R[:,3]>=1)&(R[:,3]<=4)&(R[:,4]<=2)),((R[:,3]>=1)&(R[:,3]<=4)&(R[:,4]>=3)),((R[:,3]>=5)&(R[:,4]<=2))])
WREC=[(OFF[i]+t,OFF[i]+t+d,i,t,d)for i in range(9)for d in range(2,13)for t in range(L[i]-d)]
WX=np.array([r[0]for r in WREC]);WY=np.array([r[1]for r in WREC]);WH=np.array([int.from_bytes(hashlib.sha256(f'760000001/{x}/{y}'.encode()).digest()[:4],'little')%2 for x,y,*_ in WREC])
def flatness(S,wrong=False):
 v=[x for i,s in enumerate(S)for x in(s if wrong else s[OPEN[i]:])];h=np.bincount(v,minlength=83);p2=float(np.dot(h,h)/len(v)**2);b=float(83*np.dot(h,h)/len(v)-len(v));return p2,b

def mask_keys(H,wrong=False):
 out=set()
 for h in H:
  i,j=h['i'],h['j'];start,other=h['start'],h['other_start']
  if wrong:other=start-(other-start)
  for k in range(h['length']):
   t,u=start+k,other+k
   if not(0<=t<L[i]and 0<=u<L[j]):continue
   x,y=CANON[OFF[i]+t],CANON[OFF[j]+u];out.add(min(x,y)*N+max(x,y))
 return np.fromiter(out,dtype=np.int64)

def zero(S=None,sites=None):
 c=[0]*5;op=[0]*5;ss=set(map(tuple,sites))if sites is not None else None
 for i,j,t,lag,a,b in ZERO:
  k=next(k for k,(lo,hi)in enumerate(V.BINS)if lo<=lag<=hi);op[k]+=1
  hit=any((min(q,r),max(q,r),t)in ss for q in a for r in b)if ss is not None else S[i][t]==S[j][t]
  c[k]+=int(hit)
 return dict(bins=c,positions=op)

def surface(S,H):
 assert list(map(len,S))==L
 s=np.concatenate(S);hit=s[X]==s[Y];keep=~np.isin(KEY,mask_keys(H));p2,b=flatness(S)
 out={'p2':p2,'b':b}
 for tag,kk in [('raw',np.ones(len(R),bool)),('M',keep)]:
  c=np.bincount(B[kk&hit],minlength=35);op=np.bincount(B[kk],minlength=35);e=op*p2
  out[tag]=dict(C=c.tolist(),Op=op.tolist(),E=e.tolist(),A=(c-e).tolist())
  out[tag]['primary']={p:dict(C=int(np.sum(hit&kk&sel)),Op=int(np.sum(kk&sel)),E=float(np.sum(kk&sel)*p2),A=float(np.sum(hit&kk&sel)-np.sum(kk&sel)*p2))for p,sel in zip(PR,SEL)}
 out['halves']=[[float(np.sum(hit&keep&sel&(HALF==h))-np.sum(keep&sel&(HALF==h))*p2)for h in (0,1)]for sel in SEL]
 wh=s[WX]==s[WY];out['within']=int(wh.sum());out['within_halves']=[int(np.sum(wh&(WH==h)))for h in (0,1)]
 out['S2']=sum(s0[t]==s1[t]for i,s0 in enumerate(S)for j,s1 in enumerate(S)if i<j for t in range(fork(i,j)+1,min(fork(i,j)+33,L[i],L[j])))
 out['zero']=zero(S);return out

def desc(v):
 a=sorted(map(float,v));n=len(a)
 if not n:return dict(n=0,median=None,central95=None,median_exact95=None)
 q=lambda p:a[min(n-1,max(0,math.ceil(n*p)-1))];k=int(binom.ppf(.025,n,.5))
 return dict(n=n,median=float(statistics.median(a)),mean=float(statistics.mean(a)),central95=[q(.025),q(.975)],central99=[q(.005),q(.995)],median_exact95=[a[k-1],a[n-k]]if k else [None,None],min=a[0],max=a[-1])
def corr(x,y):
 if len(x)<3 or len(set(x))<2 or len(set(y))<2:return None
 return float(spearmanr(x,y).statistic)
def sb(r):return max(0.,min(1.,2*r/(1+r)))if r is not None and r>-1 else None

def summarize(rows):
 out={}
 for streamid,arm,lang in sorted({(r['stream'],r['arm'],l)for r in rows for l in ('all',r['language'])}):
  v=[r for r in rows if r['stream']==streamid and r['arm']==arm and(lang=='all'or r['language']==lang)];z={'n':len(v),'primaries':{},'correlation':{}}
  for k,p in enumerate(PR):
   z['primaries'][p]={tag:desc([r[tag]['primary'][p]['A']for r in v])for tag in ('raw','M')}
   rh=corr([r['halves'][k][0]for r in v],[r['halves'][k][1]for r in v]);rw=corr([r['within_halves'][0]for r in v],[r['within_halves'][1]for r in v]);rp,rwt=sb(rh),sb(rw)
   z['correlation'][p]=dict(half_rho_primary=rh,half_rho_within=rw,spearman_brown_primary=rp,spearman_brown_within=rwt,reliability_ceiling=math.sqrt(rp*rwt)if rp is not None and rwt is not None else None,rho_within=corr([r['M']['primary'][p]['A']for r in v],[r['within']for r in v]),rho_b=corr([r['M']['primary'][p]['A']for r in v],[r['b']for r in v]),rho_S2=corr([r['M']['primary'][p]['A']for r in v],[r['S2']for r in v]))
  z['surfaces']={tag:{f:[desc([r[tag][f][k]for r in v])['median']for k in range(35)]for f in ('C','Op','E','A')}for tag in ('raw','M')};out[f'{streamid}/{arm}/{lang}']=z
 return out

def source_gate(tables):
 out={}
 med=lambda s,a,l,p:tables[f'{s}/{a}/{l}']['primaries'][p]['M']['median']
 for p in PR:
  gap=med('PROSE','K0','all',p)-med('PROSE','R_6_3','all',p);mgap=med('MAP','K0','all',p)-med('MAP','R_6_3','all',p);threshold=abs(gap)/2
  source={a:abs(med('PROSE',a,'all',p)-med('MAP',a,'all',p))for a in ('K0','R_6_3')}
  language={f'{s}/{a}':abs(med(s,a,'en',p)-med(s,a,'fi',p))for s,arms in [('PROSE',('K0','K0_LOW','R_6_3')),('MAP',('K0','R_6_3','IRREG_R6_3'))]for a in arms}
  # EN/FI checks cover every verdict arm; all are required, conservative frozen interpretation.
  ok=gap!=0 and gap*mgap>0 and all(x<=threshold for x in list(source.values())+list(language.values()))
  out[p]=dict(source_light=ok,prose_gap=gap,map_gap=mgap,half_gap=threshold,source_differences=source,language_differences=language)
 return out

def fold(trial):return int.from_bytes(hashlib.sha256(f'760000002/{trial}'.encode()).digest()[:4],'little')%2

def validate_rows(rows):
 seen=set();triallang={}
 for r in rows:
  k=(r['stream'],r['trial'],r['id']);assert k not in seen,'duplicate join';seen.add(k)
  assert r['language']in ('en','fi');tl=(r['stream'],r['trial']);assert tl not in triallang or triallang[tl]==r['language'];triallang[tl]=r['language']
  assert r['fold']==fold(r['trial'])
  for tag in ('raw','M'):
   for p in PR:
    z=r[tag]['primary'][p];assert 0<=z['C']<=z['Op'];assert abs(z['A']-(z['C']-z['E']))<1e-9
 return dict(status='PASS',rows=len(rows),unique=len(seen))

def density(rows,score,a,b,scope):
 v=[r for r in rows if r['stream']==scope and r['arm']in (a,b)and r['fold']==1];assert v and all(r['fold']==1 for r in v),'training density'
 x=np.array([score(r)for r in v]);bounds=np.quantile(x,np.arange(1,10)/10);ix=np.searchsorted(bounds,x,side='right')
 counts={m:np.bincount(ix[[r['arm']==m for r in v]],minlength=10).tolist()for m in (a,b)}
 prob={m:(np.array(counts[m])+.5)/(sum(counts[m])+5)for m in (a,b)};lr=np.log2(prob[a]/prob[b]);power={m:float(np.sum(prob[m]*np.abs(lr)))for m in (a,b)}
 signed={a:float(np.sum(prob[a]*lr)),b:float(np.sum(prob[b]*(-lr)))}
 return dict(arms=[a,b],scope=scope,bounds=bounds.tolist(),counts=counts,probabilities={m:prob[m].tolist()for m in (a,b)},log2_LR=lr.tolist(),expected_abs_bits=power,expected_signed_bits=signed,pass_gate=all(q>=1 for q in power.values()),heldout_trials=sorted(set(r['trial']for r in v)))

def auc(a,b):
 if not a or not b:return None
 z=np.concatenate([a,b]);r=rankdata(z);return float((sum(r[:len(a)])-len(a)*(len(a)+1)/2)/(len(a)*len(b)))

def fit_power(rows,primaries):
 tr=[r for r in rows if r['stream']=='PROSE'and r['arm']in ('K0_LOW','R_6_3')and r['fold']==0];assert tr
 get=lambda r:np.array([r['M']['primary'][p]['A']for p in primaries])
 x={m:np.array([get(r)for r in tr if r['arm']==m])for m in ('K0_LOW','R_6_3')};means={m:v.mean(axis=0)for m,v in x.items()};cov=sum((len(v)-1)*np.atleast_2d(np.cov(v,rowvar=False))for v in x.values())/(len(tr)-2)
 w=np.linalg.pinv(cov,rcond=1e-10)@(means['K0_LOW']-means['R_6_3']);center=(means['K0_LOW']+means['R_6_3'])/2
 score=lambda r:float((get(r)-center)@w)
 ds={name:density(rows,score,a,b,s)for name,a,b,s in [('prose','K0_LOW','R_6_3','PROSE'),('map','K0','R_6_3','MAP'),('map_irreg','K0','IRREG_R6_3','MAP'),('low_report_only','K0','K0_LOW','PROSE')]}
 trainwithin=[r['within']for r in tr];cuts=np.quantile(trainwithin,[.2,.4,.6,.8]);partials={}
 for s,a,b in [('PROSE','K0_LOW','R_6_3'),('MAP','K0','R_6_3')]:
  v=[r for r in rows if r['stream']==s and r['fold']==1 and r['arm']in(a,b)];by=[];num=den=0
  for k in range(5):
   aa=[score(r)for r in v if r['arm']==a and np.searchsorted(cuts,r['within'],side='right')==k];bb=[score(r)for r in v if r['arm']==b and np.searchsorted(cuts,r['within'],side='right')==k];q=auc(aa,bb);wt=len(aa)*len(bb)
   if q is not None:num+=wt*q;den+=wt
   by.append(dict(bin=k,n_a=len(aa),n_b=len(bb),auc=q))
  partials[s]=dict(strata=by,conditional_auc=num/den if den else None,unconditional_auc=auc([score(r)for r in v if r['arm']==a],[score(r)for r in v if r['arm']==b]))
 return dict(primaries=primaries,weights=w.tolist(),center=center.tolist(),covariance=cov.tolist(),rcond=1e-10,train_trials=sorted(set(r['trial']for r in tr)),densities=ds,power_pass=ds['prose']['pass_gate']and ds['map']['pass_gate'],within_strata_cuts=cuts.tolist(),partial_auc=partials)

def score_row(r,model):return float(np.dot(np.array([r['M']['primary'][p]['A']for p in model['primaries']])-model['center'],model['weights']))

def seal_state(**changes):
 x=load(P/'CONTROL_LEDGER.json');x.update(changes);x['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',x);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json')))

def decision(s,e):
 r=s['repairs']
 if not s['controls_pass']or len(r['wrong_value_logic'])>2 or len(r['postblock_no_value'])>2 or len(r['formatting'])>3:return 'FAILED_CONTROL'
 if not s['complete']:return 'INCOMPLETE'
 if not s['source_light']:return 'SOURCE_HEAVY'
 if not s['power_pass']:return 'STATISTIC_WEAK'
 if e['both_out']:return 'CROSS_BOTH_OUT'
 p,m=e['prose_log2_LR'],e['map_log2_LR']
 if p>=3 and m>=1:return 'CROSS_K0'
 if p<=-3 and m<=-1:return 'CROSS_CONTEXT'
 if(p>=3 and m<1)or(p<=-3 and m>-1):return 'SOURCE_DEPENDENT'
 return 'CROSS_NEITHER'

def finalizer(rows,eye,ledger=P/'CONTROL_LEDGER.json'):
 s=load(ledger);assert sha(ledger)==load(ledger.with_name('CONTROL_STATE_SEAL.json'))['ledger_sha256'],'unsealed control state'
 assert all(x['status']=='DONE'for x in s['items'].values());validation=validate_rows(rows)
 if s['source_light']and s['power_pass']and s['complete']:assert s['sealed_before_eye']and s['eye_open_attempts']==1,'Eye before seal'
 return dict(label=decision(s,eye),state=s,validation=validation,eye=eye)

def renderer(z):return z['label']+'\n'+json.dumps(z['eye'],sort_keys=True)+'\n'
# Report-only Stage1 plaintext audit. Never called for Eye data.
ZI=np.array([OFF[i]+t for i,j,t,lag,a,b in ZERO]);ZJ=np.array([OFF[j]+t for i,j,t,lag,a,b in ZERO]);ZB=np.array([next(k for k,(lo,hi)in enumerate(V.BINS)if lo<=lag<=hi)for i,j,t,lag,a,b in ZERO])
def tie_split(p):
 s=np.concatenate(p['S']);pt=np.concatenate(p['pt']);hit=s[ZI]==s[ZJ];tie=pt[ZI]==pt[ZJ];delimiter=None
 if p.get('key',{}).get('law')=='FRAME_PRODUCT':delimiter=p['key']['letter_map'].index(0)
 dt=tie&(pt[ZI]==delimiter)if delimiter is not None else np.zeros(len(ZI),bool)
 out={}
 for name,sel in [('tie',tie),('unequal',~tie),('delimiter_tie',dt),('other_tie',tie&~dt)]:
  c=np.bincount(ZB[hit&sel],minlength=5);op=np.bincount(ZB[sel],minlength=5);out[name]=dict(C=c.tolist(),Op=op.tolist(),rate83=[float(83*x/n)if n else None for x,n in zip(c,op)])
 n=int(hit.sum());out.update(events=n,true_share=float(np.sum(hit&tie)/n)if n else None,delimiter=delimiter,delimiter_share=float(np.mean(pt==delimiter))if delimiter is not None else None,delimiter_return_share=float(np.sum(hit&dt)/n)if n else None)
 s2hit=s[S2I]==s[S2J];s2tie=pt[S2I]==pt[S2J]
 out.update(S2_raw_unequal=int(np.sum(s2hit&~s2tie)),S2_raw_tie=int(np.sum(s2hit&s2tie)),S2_raw_opportunities=len(S2I),S2_unequal_opportunities=int(np.sum(~s2tie)))
 assert sum(out['tie']['C'])+sum(out['unequal']['C'])==n
 assert sum(out['delimiter_tie']['C'])+sum(out['other_tie']['C'])==sum(out['tie']['C'])
 return out

def validate_tie_split(p,z):
 ans={name:dict(C=[0]*5,Op=[0]*5)for name in ('tie','unequal','delimiter_tie','other_tie')}
 delimiter=p['key']['letter_map'].index(0)if p.get('key',{}).get('law')=='FRAME_PRODUCT'else None
 for t in range(max(L)):
  nodes=[]
  for i in range(9):
   if t>=L[i]:continue
   if any(i in g for g in nodes):continue
   g=[j for j in range(i,9)if t<L[j]and(j==i or t<fork(i,j))];nodes.append(g)
  for a,b in itertools.combinations(nodes,2):
   i,j=a[0],b[0];lag=t-fork(i,j)
   if not 1<=lag<=64:continue
   k=next(k for k,(lo,hi)in enumerate(V.BINS)if lo<=lag<=hi);tie=p['pt'][i][t]==p['pt'][j][t];dt=tie and p['pt'][i][t]==delimiter
   for name in (['tie','delimiter_tie'if dt else'other_tie']if tie else['unequal']):
    ans[name]['Op'][k]+=1;ans[name]['C'][k]+=int(p['S'][i][t]==p['S'][j][t])
 assert all(ans[n][f]==z[n][f]for n in ans for f in ('C','Op'));return True

def summarize_ties(rows):
 out={}
 for cell in sorted({r['cell']for r in rows}):
  v=[r for r in rows if r['cell']==cell];z=dict(n=len(v),machine=v[0]['machine'])
  for name in ('tie','unequal','delimiter_tie','other_tie'):
   z[name]=dict(C=[desc([r[name]['C'][k]for r in v])for k in range(5)],rate83=[desc([r[name]['rate83'][k]for r in v if r[name]['rate83'][k]is not None])for k in range(5)],pooled_rate83=[83*sum(r[name]['C'][k]for r in v)/sum(r[name]['Op'][k]for r in v)if sum(r[name]['Op'][k]for r in v)else None for k in range(5)])
  z['events']=desc([r['events']for r in v]);z['true_share']=desc([r['true_share']for r in v if r['true_share']is not None]);z['largest_unequal_total']=max(sum(r['unequal']['C'])for r in v);z['largest_unequal_S2']=max(r['S2_raw_unequal']for r in v);z['S2_raw_unequal']=desc([r['S2_raw_unequal']for r in v])
  z['matched']=dict(n=sum(r['matched']for r in v),true_share=desc([r['true_share']for r in v if r['matched']and r['true_share']is not None]))
  if v[0]['machine']=='FRAME_PRODUCT_c32':
   vv=[r for r in v if r['delimiter_share']is not None];z['delimiter_share']=desc([r['delimiter_share']for r in vv]);z['delimiter_return_share']=desc([r['delimiter_return_share']for r in vv if r['delimiter_return_share']is not None]);z['true_vs_delimiter_share_rho']=corr([r['delimiter_share']for r in vv],[r['true_share']or 0 for r in vv]);z['by_delimiter_share']={str(k):dict(n=len(w),true_share=desc([r['true_share']for r in w if r['true_share']is not None]),delimiter_return_share=desc([r['delimiter_return_share']for r in w if r['delimiter_return_share']is not None]))for k,w in ((k,[r for r in vv if min(4,int(r['delimiter_share']*20))==k])for k in range(5))}
  out[cell]=z
 return out
# S2 is the historical raw first32 body-pair count, with1152 opportunities.
S2I=np.array([OFF[i]+c for i,j in itertools.combinations(range(9),2)for c in range(fork(i,j)+1,fork(i,j)+33)])
S2J=np.array([OFF[j]+c for i,j in itertools.combinations(range(9),2)for c in range(fork(i,j)+1,fork(i,j)+33)])
assert len(S2I)==len(S2J)==1152
