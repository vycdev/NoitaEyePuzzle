import os,sys,json,hashlib,datetime,math,statistics,collections,importlib.util
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
sys.dont_write_bytecode=True
from scipy.stats import beta
R=Path(__file__).resolve().parents[2]; P=Path(__file__).resolve().parent; SRC=R/'results/two_class_redteam_20261029'; O=[24,24,24,5,9,5,20,20,20]; BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def loadmod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
C=loadmod('card',R/'scripts/marathon8b_card_20261029.py'); I=loadmod('ind',SRC/'step113_independent.py'); T=loadmod('onset',R/'results/two_class_deck_20261029/onset.py')
def stamp(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-datetime.datetime.fromisoformat('2026-10-29T14:32:24+00:00')).total_seconds(); assert elapsed<7200
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed})+'\n')
def rows(path):
 with path.open() as f:return [json.loads(l) for l in f]
def classify(k):
 assert k['declared_family']=='two_class_fixed'
 F=set(k['regionF']); N=set(k['regionN']); S=k['S']; n=len(S)
 assert len(F)==len(k['regionF']) and len(N)==len(k['regionN']) and not F&N and F|N==set(range(n)) and sorted(S)==list(range(n))
 a={p for p in F if S[p] in N}; b={p for p in N if S[p] in F};pairs=k['shuffleCross']
 assert all(len(x)==2 and x[0] in F and x[1] in N for x in pairs)
 assert len(a)==len(b)==len(pairs) and a=={x[0] for x in pairs} and b=={x[1] for x in pairs}
 return len(a)
def lag(S):
 counts=[0]*64;opp=[0]*64
 for i,a in enumerate(S):
  for b in S[i+1:]:
   end=min(len(a),len(b)); d=0
   while d<end and a[d]==b[d]:d+=1
   if d==0 or d==end:continue
   for k in range(1,min(64,end-d-1)+1):
    opp[k-1]+=1;counts[k-1]+=int(a[d+k]==b[d+k])
 return counts,opp
def measure(q):
 S=q['S']; v=[x for a,o in zip(S,O) for x in a[o:]];freq=collections.Counter(v); n=len(v);b=83*sum(x*x for x in freq.values())/n-n
 cs=[collections.Counter(a[o:]) for a,o in zip(S,O)];ns=[len(a)-o for a,o in zip(S,O)];N=sum(ns)
 c6=sum(166/N*sum((cs[i][v]-ns[i]/83)*(cs[j][v]-ns[j]/83) for v in range(83)) for i in range(9) for j in range(i+1,9))
 ct,op=lag(S);s2=sum(ct[:32]);return {'b':b,'C6':c6,'S2':s2,'E8':sum(ct[:8])/s2 if s2 else None,'counts':ct,'opportunities':op}
def mask(q):
 rep=[set() for _ in O]
 for h in q['H']:
  rep[h['i']].update(range(h['start'],h['end']));rep[h['j']].update(range(h['other_start'],h['other_end']))
 b=[set(range(x)) for x in O];bc=[x|y for x,y in zip(b,rep)];S=q['S']
 def npos(m):return sum(sum(t not in m[i] for t in range(len(a))) for i,a in enumerate(S))
 def npair(m):return sum(sum(t not in m[i] and t+1 not in m[i] for t in range(len(a)-1)) for i,a in enumerate(S))
 return {'all_positions':sum(map(len,S)),'b_positions':npos(b),'bc_positions':npos(bc),'b_pairs':npair(b),'bc_pairs':npair(bc),'repeat_positions':sum(map(len,rep))}
def precheck(packets,scores):
 for n in range(3):
  s=list(range(6));cross=[]
  for j in range(n):s[j],s[3+j]=s[3+j],s[j];cross.append([j,3+j])
  k={'declared_family':'two_class_fixed','regionF':[0,1,2],'regionN':[3,4,5],'S':s,'shuffleCross':cross};assert classify(k)==n
  if n==1:
   bad=dict(k,declared_family='other')
   try:classify(bad);raise RuntimeError('bad class accepted')
   except AssertionError:pass
   bad=dict(k,regionF=[0,1,3])
   try:classify(bad);raise RuntimeError('bad region class accepted')
   except AssertionError:pass
   bad=dict(k,shuffleCross=[[1,3]])
   try:classify(bad);raise RuntimeError('bad list accepted')
   except AssertionError:pass
 fixture=[{'k':0 if i<128 else 1,'corner':i<24} for i in range(256)];assert [(sum(r['k']==k for r in fixture),sum(r['k']==k and r['corner'] for r in fixture)) for k in (0,1)]==[(128,24),(128,0)] and sum(r['corner'] for r in fixture)==24
 err=0
 for q in packets[:16]:
  x=measure(q);t=T.recount(q['S']);saved=scores[(q['trial'],q['level'])];cm,ms=C.scalars(q['S'],q['H']);im=I.measure(q,O)
  assert x['counts']==t['lag_counts'] and x['opportunities']==t['opportunities'] and x['S2']==saved['S2']==q['values']['S2'];assert mask(q)==ms
  # Saved packet rows carry the first 32 lag counts and opportunities, not 33–64.
  savedct=[sum(k in row['distances'] for row in q['values']['rows']) for k in range(1,33)]; savedop=[sum(row['start']<=row['divergence']+k<row['end'] for row in q['values']['rows']) for k in range(1,33)]
  assert x['counts'][:32]==savedct and x['opportunities'][:32]==savedop
  for k in ('b','C6','E8'):
   vals=[x[k],saved[k],im[k]]+([cm[k]] if k=='b' else []);err=max(err,max(vals)-min(vals));assert max(vals)-min(vals)<=1e-9
 return {'status':'PASS','hand_crossings':[0,1,2],'mislabeled_class':'rejected (family and inconsistent region labels)','corrupt_shuffleCross':'rejected','fixture':{'n':[128,128],'corners':[24,0],'pooled':24},'saved_packets':16,'saved_first_32_lags':'exact','all_64_lags_independent_implementations':'exact','saved_lags_33_64':'not stored; independent recount compared','graph_independent_masks':'exact','max_scalar_error':err}
def ci(k,n):return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def dist(x):
 x=sorted(v for v in x if v is not None);n=len(x);lo=math.ceil(.025*n);hi=math.ceil(.975*n);return {'median':statistics.median(x),'central95':[x[lo-1],x[hi-1]],'ranks':[lo,hi],'defined':n} if n else None
def summarize(rs):
 n=len(rs);result={'n':n,'language':dict(collections.Counter(x['language'] for x in rs))}
 for name in ('corner','triple','onset','sensitivity'):
  k=sum(x[name] for x in rs);result[name]={'count':k,'ci95':ci(k,n)}
 for name in ('b','C6','S2','E8','letter_cross_fraction','action_cross_sites'):
  result[name]=dist([x[name] for x in rs])
 result['undefined_E8']=sum(x['E8'] is None for x in rs)
 result['lag_bins']=[{'range':[a,b],'returns':sum(sum(r['counts'][a-1:b]) for r in rs),'opportunities':sum(sum(r['opportunities'][a-1:b]) for r in rs)} for a,b in BINS]
 result['actions_with_crossings']=sum(x['action_cross_count'] for x in rs);result['actions_total']=sum(x['action_count'] for x in rs)
 result['action_cross_sites_total']=sum(x['action_cross_sum'] for x in rs)
 result['action_cross_histogram']={str(i):sum(r['action_cross_histogram'].get(str(i),0) for r in rs) for i in sorted({int(j) for r in rs for j in r['action_cross_histogram']})}
 return result
stamp('begin precheck')
packets=[q for q in rows(SRC/'generated/confirm_packets.jsonl') if q['level']==3 and q['m']==16]; scores={(q['trial'],q['level']):q for q in rows(SRC/'generated/confirm_scores.jsonl')};assert len(packets)==256 and len({q['trial'] for q in packets})==256 and all((q['trial'],3) in scores for q in packets)
try:p=precheck(packets,scores)
except Exception as e:
 (P/'INCOMPLETE.json').write_text(json.dumps({'status':'INCOMPLETE','error':repr(e)},indent=2)+'\n');raise
raw=(json.dumps(p,indent=2)+'\n').encode();(P/'PRECHECK_PASS.json').write_bytes(raw);(P/'PRECHECK_PASS.sha256').write_text(hashlib.sha256(raw).hexdigest()+'  PRECHECK_PASS.json\n');stamp('precheck PASS; begin census')
records=[]
for q in packets:
 k=q['key']; F=set(k['regionF']);N=set(k['regionN']);x=measure(q);cross=classify(k)
 # Separate expression on the inverse permutation for label verification.
 inv=[0]*len(k['S'])
 for i,v in enumerate(k['S']):inv[v]=i
 assert cross==sum(inv[v] in N for v in F)==sum(k['S'][v] in F for v in N)
 ind=I.measure(q,O); t=T.recount(q['S']);saved=scores[(q['trial'],3)]
 assert x['counts']==t['lag_counts'] and x['opportunities']==t['opportunities'] and x['S2']==ind['S2']==saved['S2']
 for z in ('b','C6','E8'):assert (x[z] is None and ind[z] is None and saved[z] is None) or max(x[z],ind[z],saved[z])-min(x[z],ind[z],saved[z])<1e-9
 c=x['b']>=110.904 and x['S2']<=66;tr=c and x['C6']>=32.5091324;on=x['E8'] is not None and x['E8']<=.227;sen=x['E8'] is not None and x['E8']<=15/66
 assert sen==(saved['E8'] is not None and saved['E8']<=15/66)
 assert c==(saved['b']>=110.904 and saved['S2']<=66) and tr==(saved['b']>=110.904 and saved['S2']<=66 and saved['C6']>=32.5091324) and on==(saved['E8'] is not None and saved['E8']<=.227)
 pairs=[p for ps in k['pairs'] for p in ps];action=[sum(u[i] not in F for i in F) for u in k['actions']];assert all(a==sum(u[i] in F for i in N) for a,u in zip(action,k['actions']))
 records.append(dict(trial=q['trial'],language=q['language'],kS=cross,**x,corner=c,triple=tr,onset=on,sensitivity=sen,letter_cross_fraction=sum((a in F)!=(b in F) for a,b in pairs)/len(pairs),action_cross_sites=statistics.median(action),action_cross_histogram=dict(collections.Counter(map(str,action))),action_cross_sum=sum(action),action_cross_count=sum(a>0 for a in action),action_count=len(action)))
zero=[r for r in records if r['kS']==0];positive=[r for r in records if r['kS']>0];assert (len(zero),len(positive))==(132,124) and sum(r['corner'] for r in records)==16 and sum(r['triple'] for r in records)==13
out={'pooled':summarize(records),'kS_zero':summarize(zero),'kS_positive':summarize(positive),'validation':{'inverse_labels':256,'cutoff_memberships':256,'scalar_independent':256,'lags_independent':256}}
for name in ('corner','triple','onset','sensitivity'):
 assert out['pooled'][name]['count']==sum(out[k][name]['count'] for k in ('kS_zero','kS_positive'))
for i in range(5):
 for z in ('returns','opportunities'):assert out['pooled']['lag_bins'][i][z]==sum(out[k]['lag_bins'][i][z] for k in ('kS_zero','kS_positive'))
for z in ('n','undefined_E8','actions_with_crossings','actions_total','action_cross_sites_total'):assert out['pooled'][z]==sum(out[k][z] for k in ('kS_zero','kS_positive'))
for lang in ('en','fi'):assert out['pooled']['language'].get(lang,0)==sum(out[k]['language'].get(lang,0) for k in ('kS_zero','kS_positive'))
for j,v in out['pooled']['action_cross_histogram'].items():assert v==sum(out[k]['action_cross_histogram'].get(j,0) for k in ('kS_zero','kS_positive'))
(P/'CENSUS.json').write_text(json.dumps(out,indent=2)+'\n');(P/'generated/records.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in records));stamp('census and independent reconstruction complete');print(json.dumps(out,indent=2))
