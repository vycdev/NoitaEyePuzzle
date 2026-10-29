#!/Users/vycdev/eyeloop/venv/bin/python
"""Informed, independently coded saved-packet recount and inverse-location replay."""
import collections, hashlib, itertools, json, pathlib, sys, time
from scipy.stats import beta
ROOT=pathlib.Path(__file__).resolve().parent
OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/fixed_arm_long_return_census_20261029')
GEN=ROOT/'generated'; ARMS=['TB3','RP16','FA16','SR12']; LENGTHS=[98,102,117,101,136,123,118,119,113]
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def sha(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def load_packets():
 p=OLD/'generated/main_packets.jsonl'; seal=json.loads((OLD/'MAIN_CLOSED_SEAL.json').read_text());assert sha(p)=={k:seal['packets'][k] for k in ('bytes','sha256')};return [json.loads(s) for s in p.read_text().splitlines()]
def validate_packets(qs,ids):
 assert len(qs)==4*len(ids)
 assert {(q['trial'],q['id']) for q in qs}==set(itertools.product(ids,ARMS))
 for t in ids:
  g=[q for q in qs if q['trial']==t];assert len({q['source_hash'] for q in g})==len({q['base_key_hash'] for q in g})==len({q['language'] for q in g})==1
 for q in qs:
  assert q['language']==('en' if q['trial']%9<3 else 'fi');assert q['key']['id']==q['id'] and q['key']['trial']==q['trial'];assert [len(x) for x in q['pt']]==[len(x) for x in q['S']]==LENGTHS
# First mismatch is absolute zero-based d; lag positions 1..64, truncated at the shorter message.
# Positive shared prefix required; no first mismatch means ineligible. RF missing if no returns.
def direct(a,b):
 n=min(len(a),len(b)); ds=[i for i in range(n) if a[i]!=b[i]]
 if not ds or ds[0]==0:return None
 d=ds[0]; eq=[a[i]==b[i] for i in range(d,min(n,d+65))]; hits={i for i in range(1,len(eq)) if eq[i]}; starts=sorted(i for i in hits if i-1 not in hits); runs=[[i,next((j-i for j in range(i+1,len(eq)+1) if j not in hits),None)] for i in starts]
 mask=len(eq)>=25 and eq[:25]==[False]*4+[True]*4+[False]*4+[True]*13
 return {'d':d,'opportunities':len(eq)-1,'mask_eligible':len(eq)>=25,'mask':mask,'strict24':mask and d==24,'d24_eligible':d==24 and len(eq)>=25,'extended':mask and len(eq)>25 and eq[25],'runs':runs,'Lmax':max((n for _,n in runs),default=0),'N4':sum(n>=4 for _,n in runs),'N8':sum(n>=8 for _,n in runs),'returns':len(hits),'RF_numerator':sum(n for _,n in runs if n>=2)}
def streaming(a,b):
 d=None; prefix=0
 for x,y in zip(a,b):
  if x!=y:d=prefix;break
  prefix+=1
 if d is None or d==0:return None
 runs=[]; open_at=None; returns=0; opp=0; mask=True; eligible=False; extended=False
 pattern=[0]*4+[1]*4+[0]*4+[1]*13
 for lag in range(65):
  idx=d+lag
  if idx>=min(len(a),len(b)):break
  hit=a[idx]==b[idx]
  if lag<25:mask &= hit==bool(pattern[lag]);eligible=lag==24
  if lag==25:extended=hit
  if lag==0:continue
  opp+=1;returns+=hit
  if hit and open_at is None:open_at=lag
  if not hit and open_at is not None:runs.append([open_at,lag-open_at]);open_at=None
 if open_at is not None:runs.append([open_at,opp+1-open_at])
 mask=bool(eligible and mask)
 return {'d':d,'opportunities':opp,'mask_eligible':eligible,'mask':mask,'strict24':mask and d==24,'d24_eligible':d==24 and eligible,'extended':bool(mask and extended),'runs':runs,'Lmax':max([v for _,v in runs],default=0),'N4':sum(v>=4 for _,v in runs),'N8':sum(v>=8 for _,v in runs),'returns':returns,'RF_numerator':sum(v for _,v in runs if v>=2)}
def row(q,i,j):
 x=direct(q['S'][i],q['S'][j]); assert x==streaming(q['S'][i],q['S'][j]);return dict(trial=q['trial'],arm=q['id'],language=q['language'],i=i,j=j,eligible=x is not None,**(x or {}))
# Deterministic chart RNG implements the pinned JS arithmetic and salt; no old engine is imported.
class Rand:
 def __init__(self,*tags):self.s=int.from_bytes(hashlib.sha256(json.dumps([271000000,*tags],separators=(',',':')).encode()).digest()[:4],'little')
 def below(self,n):
  mask=0xffffffff;self.s=(self.s+0x6d2b79f5)&mask;t=((self.s^(self.s>>15))*(self.s|1))&mask;t=((t+(((t^(t>>7))*(t|61))&mask))&mask)^t;return (((t^(t>>14))&mask)*n)>>32
def inverse(seq):
 x=[0]*len(seq)
 for i,v in enumerate(seq):x[v]=i
 return x
def chart(k,tag):
 r=Rand('chart',k['id'],k['trial'],tag);p=list(range(83))
 for region in (k['regionF'],k['regionN']):
  sh=region[:]
  for i in range(len(sh)-1,0,-1):
   j=r.below(i+1);sh[i],sh[j]=sh[j],sh[i]
  for x,y in zip(region,sh):p[x]=y
 return inverse(p)
def physical(q):
 k=q['key'];arm=q['id']; A=len(k['read']);reads=k['read']; invact=[inverse(p) for p in k['actions']];base=inverse(k['deck']);assert sorted(k['deck'])==list(range(83)) and len(set(reads))==A; spare=min(set(range(83))-set(reads)); cache={}; traces=[]
 for pt,ct,decl in zip(q['pt'],q['S'],q['trace']):
  state=base[:]; hist=[A]*12 if arm=='SR12' else []; last=None; tr=[];guards=0
  for a,c in zip(pt,ct):
   if arm=='TB3':loc=state[:]
   elif arm=='RP16':
    loc=base[:]
    for h in hist:loc=[invact[h][p] for p in loc]
   elif arm=='FA16':
    aa,bb=1,0
    for h in hist:bb=(bb+aa*k['beta'][h])%83;aa=aa*k['alpha'][h]%83
    z=pow(aa,-1,83);loc=[z*(p-bb)%83 for p in base]
   elif arm=='SR12':
    tag=sum((1<<i)*h for i,h in enumerate(hist))%83
    if tag not in cache:cache[tag]=chart(k,tag)
    loc=[cache[tag][p] for p in base]
   else:raise ValueError(arm)
   guard=last is not None and loc[last] in reads
   guard_site=loc[last] if guard else None
   if guard:
    other=loc.index(spare);loc[last],loc[other]=loc[other],loc[last];guards+=1
   assert 0<=a<A and loc[c]==reads[a] and loc.index(reads[a])==c and c!=last
   # retained machine state at onset: TB3 deck; others FIFO; previous output for every arm.
   tr.append({'history':hist[:],'last':last,'deck':state[:] if arm=='TB3' else None,'guard':bool(guard),'guard_site':guard_site})
   last=c
   if arm=='TB3':state=[invact[a][p] for p in state]
   elif arm in ('RP16','FA16'):hist=(hist+[a])[-16:]
   else:hist=(hist+[a])[-12:]
  assert guards==decl['guards'];traces.append(tr)
 return traces
def cp(k,n):return [0.0 if not k else float(beta.ppf(.025,k,n-k+1)),1.0 if k==n else float(beta.ppf(.975,k+1,n-k))]
def aggregate(rows):
 result={}
 for arm in ARMS:
  result[arm]={}
  for lang in ('all','en','fi'):
   rr=[r for r in rows if r['arm']==arm and (lang=='all' or r['language']==lang)];groups=collections.defaultdict(list)
   for r in rr:groups[r['trial']].append(r)
   n=len(groups); event=sum(any(r.get('Lmax',0)>=13 for r in g) for g in groups.values()); mask=sum(any(r.get('mask',False) for r in g) for g in groups.values()); histogram=collections.Counter(z for r in rr for _,z in r.get('runs',[])); total=sum(r.get('returns',0) for r in rr); numer=sum(r.get('RF_numerator',0) for r in rr)
   result[arm][lang]={'groups':n,'run_groups':event,'run_ci':cp(event,n),'mask_groups':mask,'mask_ci':cp(mask,n),'exact13_groups':sum(any(z==13 for r in g for _,z in r.get('runs',[])) for g in groups.values()),'longer_groups':sum(any(z>13 for r in g for _,z in r.get('runs',[])) for g in groups.values()),'eligible_pairs':sum(r['eligible'] for r in rr),'mask_eligible_pairs':sum(r.get('mask_eligible',False) for r in rr),'d24_eligible_pairs':sum(r.get('d24_eligible',False) for r in rr),'mask_pairs':sum(r.get('mask',False) for r in rr),'strict24_pairs':sum(r.get('strict24',False) for r in rr),'extended_pairs':sum(r.get('extended',False) for r in rr),'max':max((r.get('Lmax',0) for r in rr),default=0),'hist':dict(sorted(histogram.items())),'N4':sum(r.get('N4',0) for r in rr),'N8':sum(r.get('N8',0) for r in rr),'returns':total,'RF_numerator':numer,'RF':numer/total if total else None}
 return result
def controls():
 count=0
 for n in range(1,12):
  for bits in itertools.product((0,1),repeat=n):
   a=[0]*(n+2);b=[0,1]+list(bits);assert direct(a,b)==streaming(a,b);count+=1
 assert direct([0,1],[1,1]) is None and direct([0,0],[0,0]) is None
 for n in (13,17):
  a=[0]*80;b=[0,1]+[0]*n+[1]*(78-n);r=direct(a,b);assert r['runs']==[[1,n]];b[8]=1;assert direct(a,b)['Lmax']<n
 a=[0]*90;b=[0]+[1]*4+[0]*4+[1]*4+[0]*13+[1]*64;r=direct(a,b);assert r['mask'] and r['runs']==[[4,4],[12,13]];b[14]=1;assert not direct(a,b)['mask']
 a=[0]*80;b=[0,1]+[0]*78;assert direct(a,b)['runs']==[[1,64]]
 assert not direct([0]*5,[0,1,1,1,1])['mask_eligible'];assert direct([0,1],[0,2])['opportunities']==0
 for aa,bb in [([0,1],[1,1]),([0,0],[0,0]),([0]*5,[0,1,1,1,1]),([0,1],[0,2]),([0]*80,[0,1]+[0]*78)]:assert direct(aa,bb)==streaming(aa,bb)
 return {'binary_strings':count,'boundary_13_17_mask_broken_clipping_missing':'PASS'}
def check_rows(qs,rows):
 expected=[row(q,i,j) for q in qs for i in range(9) for j in range(i+1,9)];assert rows==expected
 for r in rows:
  if r['eligible']:
   assert 0<=r['opportunities']<=64 and sum(n for _,n in r['runs'])==r['returns'] and r['RF_numerator']<=r['returns']<=r['opportunities']
def with_records(qs,negative_limit=32):
 rows=[];witnesses=[];negatives=[];packetstats=[]
 for q in qs:
  traces=physical(q);packetstats.append({'trial':q['trial'],'arm':q['id'],'characters':sum(map(len,q['pt'])),'guards':sum(t['guard'] for tr in traces for t in tr)})
  for i in range(9):
   for j in range(i+1,9):
    r=row(q,i,j);rows.append(r)
    if not r['eligible']:continue
    for lag,n in r['runs']:
     if n<13:continue
     start=r['d']+lag;end=start+n; ti,tj=traces[i],traces[j];p=q['pt'];c=q['S'];assert c[i][start:end]==c[j][start:end]
     checks=[]
     for t in range(start,end):
      x,y=ti[t],tj[t];checks.append({'plaintext_equal':p[i][t]==p[j][t], 'fifo_equal':x['history']==y['history'], 'previous_equal':x['last']==y['last'], 'guard_equal':x['guard']==y['guard'], 'full_state_equal':x['history']==y['history'] and x['last']==y['last'] and x['deck']==y['deck'], 'guard_choices':[x['guard'],y['guard']]})
     assert start==r['d']+1 or c[i][start-1]!=c[j][start-1];assert end==min(len(c[i]),len(c[j]),r['d']+65) or c[i][end]!=c[j][end]
     witnesses.append({'trial':q['trial'],'arm':q['id'],'pair':[i,j],'start':start,'length':n,'boundary_pass':True,'onset_states':[ti[start],tj[start]],'through':checks})
    if len(negatives)<negative_limit and r['Lmax']<13 and not r['mask']:
     negatives.append({'trial':q['trial'],'arm':q['id'],'pair':[i,j],'d':r['d'],'runs':r['runs'],'onset_states':[traces[i][r['d']],traces[j][r['d']]],'slice_equalities':[q['S'][i][t]==q['S'][j][t] for t in range(r['d'],min(len(q['S'][i]),len(q['S'][j]),r['d']+65))]})
 return rows,witnesses,negatives,packetstats
def discordance(rows):
 out={}
 for a in ARMS[1:]:
  out[a]={}
  for event in ('run','mask'):
   f=lambda r:(r.get('Lmax',0)>=13 if event=='run' else r.get('mask',False));groups={t:{b:any(f(r) for r in rows if r['trial']==t and r['arm']==b) for b in ('TB3',a)} for t in sorted(set(r['trial'] for r in rows))};v=collections.Counter((g[a],g['TB3']) for g in groups.values());out[a][event]={'candidate_only':v[True,False],'control_only':v[False,True],'both':v[True,True],'neither':v[False,False]}
 return out
def write_jsonl(path,rows):path.write_text(''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in rows))
def compare(expected,actual,path=''):
 out=[]
 if isinstance(expected,dict) and isinstance(actual,dict):
  for k in sorted(set(expected)|set(actual)):
   p=path+'/'+str(k)
   if k not in expected:out.append({'path':p,'kind':'extra','actual':actual[k]})
   elif k not in actual:out.append({'path':p,'kind':'missing','expected':expected[k]})
   else:out.extend(compare(expected[k],actual[k],p))
 elif isinstance(expected,list) and isinstance(actual,list):
  if len(expected)!=len(actual):out.append({'path':path,'kind':'length','expected':len(expected),'actual':len(actual)})
  for i,(x,y) in enumerate(zip(expected,actual)):out.extend(compare(x,y,path+'/'+str(i)))
 elif isinstance(expected,(int,float)) and not isinstance(expected,bool) and isinstance(actual,(int,float)) and not isinstance(actual,bool):
  if abs(expected-actual)>1e-12:out.append({'path':path,'kind':'value','expected':expected,'actual':actual})
 elif type(expected)!=type(actual) or expected!=actual:out.append({'path':path,'kind':'value','expected':expected,'actual':actual})
 return out
def corrupt_controls(qs,rows):
 def rejects(fn):
  try:fn()
  except (AssertionError,ValueError,KeyError,IndexError):return True
  return False
 ids=sorted(set(q['trial'] for q in qs));checks={}
 checks['missing']=rejects(lambda:validate_packets(qs[:-1],ids));checks['duplicate']=rejects(lambda:validate_packets(qs[:-1]+[qs[0]],ids));
 q=json.loads(json.dumps(qs));q[0]['S'][0].pop();checks['truncated']=rejects(lambda:validate_packets(q,ids))
 q=json.loads(json.dumps(qs));q[0]['id']='BAD';checks['wrong_arm']=rejects(lambda:validate_packets(q,ids))
 q=json.loads(json.dumps(qs));q[0]['trial']+=1;checks['wrong_group']=rejects(lambda:validate_packets(q,ids))
 r=json.loads(json.dumps(rows));r[0]['opportunities']+=1;checks['bad_denominator']=rejects(lambda:check_rows(qs,r))
 r=json.loads(json.dumps(rows));r[0]['runs']=[[1,13]];checks['semantic_run_valid_hash']=rejects(lambda:check_rows(qs,r))
 r=json.loads(json.dumps(rows));r[0]['mask']=not r[0]['mask'];checks['semantic_mask_valid_hash']=rejects(lambda:check_rows(qs,r))
 q=json.loads(json.dumps(qs));q[0]['trace'][0]['guards']+=1;checks['bad_state']=rejects(lambda:physical(q[0]))
 # Explicit missing-RF and zero-event report routes, including actual CI.
 z=aggregate([{'trial':1,'arm':a,'language':'en','eligible':False} for a in ARMS]+[{'trial':2,'arm':a,'language':'fi','eligible':False} for a in ARMS]);checks['zero_events_missing_rf']=all(z[a]['all']['RF'] is None and z[a]['all']['run_groups']==0 and z[a]['all']['mask_groups']==0 for a in ARMS)
 # Exercise actual JSONL exporter and clean loader, with content-derived hash after mutation.
 temp=GEN/'control_export.jsonl';write_jsonl(temp,rows);loaded=[json.loads(s) for s in temp.read_text().splitlines()];check_rows(qs,loaded);checks['export_reload']=not compare(rows,loaded)
 for field,value in [('runs',[[1,13]]),('mask',not rows[0]['mask'])]:
  altered=json.loads(json.dumps(rows));altered[0][field]=value;write_jsonl(temp,altered);valid_hash=sha(temp);loaded=[json.loads(s) for s in temp.read_text().splitlines()];assert sha(temp)==valid_hash
  checks['disk_valid_hash_'+field]=rejects(lambda:check_rows(qs,loaded))
 temp.unlink()
 # Full altered-output instrument through the same row exporter, reload and aggregate.
 import copy
 for length in (13,17):
  fixture=copy.deepcopy(qs);q=fixture[0];a,c=q['S'][0],q['S'][1];d=24
  for t in range(d):c[t]=a[t]
  for t in range(d,d+40):c[t]=(a[t]+1)%83
  for t in range(d+4,d+8):c[t]=a[t]
  for t in range(d+12,d+12+length):c[t]=a[t]
  planted=[row(v,i,j) for v in fixture for i in range(9) for j in range(i+1,9)];check_rows(fixture,planted);write_jsonl(temp,planted);reloaded=[json.loads(x) for x in temp.read_text().splitlines()];check_rows(fixture,reloaded);z=reloaded[0];summary=aggregate(reloaded)
  checks['plant_export_report_'+str(length)]=(z['d']==24 and z['mask'] and [12,length] in z['runs'] and summary[q['id']]['all']['mask_groups']>=1)
  c[d+18]=(a[d+18]+1)%83;broken=[row(v,i,j) for v in fixture for i in range(9) for j in range(i+1,9)];check_rows(fixture,broken);write_jsonl(temp,broken);reloaded=[json.loads(x) for x in temp.read_text().splitlines()];check_rows(fixture,reloaded);aggregate(reloaded);checks['broken_export_report_'+str(length)]=not reloaded[0]['mask'] and [12,length] not in reloaded[0]['runs'];temp.unlink()
 checks['comparison_missing_extra_value']=set(x['kind'] for x in compare({'a':1,'b':2},{'a':3,'c':4}))=={'missing','extra','value'}
 assert all(checks.values()),checks;return checks
def main():
 action=sys.argv[1];qs=load_packets(); ids=json.loads((OLD/'SELECTORS.json').read_text())['main'];validate_packets(qs,ids)
 if action=='pilot':
  start=time.monotonic();ctl=controls();pilotids=[t for lang in ('en','fi') for t in ids if ('en' if t%9<3 else 'fi')==lang][:0]
  pilotids=[]
  for lang in ('en','fi'):pilotids += [t for t in ids if ('en' if t%9<3 else 'fi')==lang][:2]
  selected=[q for q in qs if q['trial'] in pilotids];rows,w,neg,pack=with_records(selected);check_rows(selected,rows);bad=corrupt_controls(selected,rows)
  # Independently check existence of noncommuting stored action permutations.
  noncommute=0
  for q in selected:
   acts=q['key']['actions'];noncommute+=any([u[v[x]] for x in range(83)]!=[v[u[x]] for x in range(83)] for u,v in itertools.combinations(acts,2))
  guard=sum(p['guards'] for p in pack);assert noncommute==len(selected) and guard>0
  seconds=time.monotonic()-start; forecast=2*seconds*(16+1+1);assert forecast+1200<10800
  dump(ROOT/'PILOT.json',{'ids':pilotids,'packets':len(selected),'pairs':len(rows),'controls':ctl,'corruption_controls':bad,'noncommuting_packets':noncommute,'guards':guard,'seconds':seconds,'forecast_seconds':forecast,'status':'PASS'});print('pilot',seconds,forecast,len(rows),noncommute,guard)
 elif action=='main':
  assert json.loads((ROOT/'PILOT.json').read_text())['status']=='PASS';start=time.monotonic();rows,w,neg,pack=with_records(qs);check_rows(qs,rows);assert len(rows)==9216 and len(pack)==256 and len(neg)==32
  write_jsonl(GEN/'pairs.jsonl',rows);write_jsonl(GEN/'witnesses.jsonl',w);write_jsonl(GEN/'negative.jsonl',neg);write_jsonl(GEN/'packets.jsonl',pack)
  dump(ROOT/'CLOSED_SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':{p.name:sha(p) for p in [GEN/'pairs.jsonl',GEN/'witnesses.jsonl',GEN/'negative.jsonl',GEN/'packets.jsonl']},'packets':len(pack),'pairs':len(rows),'witnesses':len(w),'negative':len(neg),'seconds':time.monotonic()-start});print('sealed',len(rows),len(w),time.monotonic()-start)
 elif action=='report':
  seal=json.loads((ROOT/'CLOSED_SEAL.json').read_text());assert all(sha(GEN/n)==v for n,v in seal['files'].items());rows=[json.loads(s) for s in (GEN/'pairs.jsonl').read_text().splitlines()];check_rows(qs,rows);dump(ROOT/'AGGREGATE.json',aggregate(rows));dump(ROOT/'DISCORDANCE.json',discordance(rows));print('report',len(rows))
if __name__=='__main__':main()
