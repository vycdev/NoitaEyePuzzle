import json,math,statistics,hashlib,datetime,pathlib,collections,sys
import shape
OUT=pathlib.Path(__file__).resolve().parent
L='/Users/vycdev/code/NoitaEyePuzzle-lane'
paths={'O':L+'4/results/marathon12_20261029/generated/confirm_packets.jsonl','Hb':L+'9/results/static_bias_redteam_completion_20261029/generated/confirm_packets.jsonl','TC':L+'13/results/two_class_sequenced_redteam_20261029/generated/confirm_packets.jsonl','UR':L+'2/results/marathon10_20261029/generated/confirm_packets.jsonl','anchor_confirm':L+'2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','anchor_pilot':L+'2/results/tc_late_onset_20261029/generated/pilot_packets.jsonl'}
scores={'O':L+'4/results/marathon12_20261029/generated/confirm_scores.jsonl','TC':L+'13/results/two_class_sequenced_redteam_20261029/generated/confirm_scores.jsonl','UR':L+'2/results/marathon10_20261029/generated/confirm_scores.jsonl','Hb':L+'9/results/static_bias_redteam_completion_20261029/generated/confirm_detected.jsonl'}
saved=L+'2/results/tc_lag_profile_20261029/generated/saved_shape_scores.jsonl'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def rows(p):
 with open(p) as f:
  for line in f: yield json.loads(line)
def count(a):
 c=[0]*64;n=[0]*64
 for i in range(len(a)):
  for j in range(i):
   x,y=a[i],a[j];end=min(len(x),len(y));d=next((k for k in range(end) if x[k]!=y[k]),end)
   if d==0 or d==end:continue
   for k in range(1,min(64,end-d-1)+1):
    n[k-1]+=1;c[k-1]+=x[d+k]==y[d+k]
 return c,n
def independent(a):
 c=[0]*64;n=[0]*64
 for i,x in enumerate(a):
  for y in a[i+1:]:
   lim=min(len(x),len(y));d=0
   while d<lim and x[d]==y[d]:d+=1
   if d==0 or d==lim:continue
   for pos in range(d+1,lim):
    k=pos-d
    if k>64:break
    n[k-1]+=1
    if x[pos]==y[pos]:c[k-1]+=1
 return c,n
def independent_score(c,n):
 total=sum(c[:4]); w=[n[0]*14/31,*n[1:4]]
 if not total:return 1000000.
 mu=[66*v/sum(w) for v in w]; obs=[66*v/total for v in c[:4]]
 return 2*math.fsum(x*math.log(x/y)-x+y if x else y for x,y in zip(obs,mu))
def bins(a):return [sum(a[x:y]) for x,y in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
def eligible(q,source):
 return {'O':lambda:q['id'] in ('O3','O1'),'Hb':lambda:q['w']==1.6,'TC':lambda:q['level']==3,'UR':lambda:q['id']=='UR','anchor_confirm':lambda:q['id'] in ('TB3','TB6'),'anchor_pilot':lambda:q['id']=='T0'}[source]()
def cname(q,source):return q['id'] if source in ('O','anchor_confirm','anchor_pilot') else source
def key(q,source):return (q.get('id') if source in ('O','anchor_confirm','anchor_pilot','UR') else None,q['trial'])
def preload():
 return {(q['id'],q['trial']):q for q in rows(saved)}
def auth():
 inventory=json.loads((OUT/'INVENTORY.json').read_text())
 for x in inventory['files']:
  if x['status']=='OK':
   p=pathlib.Path(x['path']);assert p.stat().st_size==x['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],p
 assert hashlib.sha256((OUT/'census.py').read_bytes()).hexdigest()==inventory['runtime_code']['census.py']
 assert hashlib.sha256((OUT/'shape.py').read_bytes()).hexdigest()==inventory['runtime_code']['shape.py']
def precheck():
 auth(); t=shape.calculate([14,31,62,124],[144,144,288,576]);assert abs(t['shape'])<1e-12
 assert abs(independent_score([14,31,62,124],[144,144,288,576]))<1e-12
 assert abs(independent_score([4,11,17,34],[144,144,288,576])-0.568639415451)<1e-9
 assert shape.calculate([0]*4,[144,144,288,576])['shape']==independent_score([0]*4,[144,144,288,576])==shape.EMPTY
 v=[1]*64; assert bins(v)==[4,4,8,16,32];assert shape.from_lags(v,[1]*64)['counts']==[4,4,8,16]
 original=shape.REGION
 try:
  z=shape.calculate([4,11,17,34],[144,144,288,576])['shape'];shape.REGION=z;assert shape.calculate([4,11,17,34],[144,144,288,576])['inside'];shape.REGION=math.nextafter(z,-math.inf);assert not shape.calculate([4,11,17,34],[144,144,288,576])['inside']
 finally:shape.REGION=original
 spike=shape.calculate([50,1,1,1],[144,144,288,576])['shape'];assert spike>t['shape']+1
 # Explicit first mismatch exclusion and short-body opportunity boundary.
 c,n=count([[0,0,1,2],[0,0,9,2]]);assert c[0]==1 and n[0]==1 and sum(n)==1 and independent([[0,0,1,2],[0,0,9,2]])==(c,n)
 ref=preload(); checked=[]
 for src in ('anchor_confirm','anchor_pilot'):
  for q in rows(paths[src]):
   if not eligible(q,src):continue
   if src=='anchor_confirm' and sum(x['arm']==q['id'] for x in checked)>=8:continue
   if src=='anchor_pilot':continue
   c,n=independent(q['S']);s=ref[key(q,src)];assert c==s['lag_counts'] and n==s['opportunities'];assert sum(c[:32])==s['S2'];assert (sum(c[:8])/sum(c[:32]) if sum(c[:32]) else None)==s['E8'];assert abs(independent_score(bins(c),bins(n))-s['shape'])<1e-9
   checked.append({'arm':q['id'],'trial':q['trial']})
 assert len(checked)==16
 dump('PRECHECK_PASS.json',{'utc':now(),'status':'PASS','fixture_template':t['shape'],'eye':shape.EYE['shape'],'spike':spike,'sentinel':shape.EMPTY,'boundary_and_inclusive_threshold':'PASS','first_mismatch_and_truncated':'PASS','anchor_ids':checked,'all64_S2_E8_saved_shape':'PASS','forecast_seconds':600,'forecast_basis':'conservative 10 minutes for a single serial census and validation; 20 minutes reserved for delivery'})
def census():
 auth();assert (OUT/'PRECHECK_PASS.json').exists();ref=preload();groups=collections.defaultdict(list);duplicates=collections.defaultdict(list);srcids=collections.defaultdict(list);checks=collections.Counter();nmissing={};outrows=[]
 joins={}
 for source,p in scores.items():
  joins[source]={}
  for s in rows(p):
   if source=='Hb' and s['w']!=1.6:continue
   if source=='TC' and s['level']!=3:continue
   if source=='O' and s['id'] not in ('O3','O1'):continue
   if source=='UR' and s['id']!='UR':continue
   k=key(s,source);assert k not in joins[source];joins[source][k]=s
 for src,p in paths.items():
  for q in rows(p):
   if not eligible(q,src):continue
   name=cname(q,src); c,n=count(q['S']);assert len(q['S'])==9 and all(x>0 for x in bins(n)[:4]);s=shape.from_lags(c,n);s2=sum(c[:32]);e8=sum(c[:8])/s2 if s2 else None
   if checks[name]<8 or name in ('TB3','TB6','T0'):
    ci,ni=independent(q['S']);assert c==ci and n==ni;assert abs(independent_score(bins(c),bins(n))-s['shape'])<1e-9;checks[name]+=1
   if name in ('TB3','TB6','T0'):
    old=ref[key(q,src)];assert c==old['lag_counts'] and n==old['opportunities'] and s2==old['S2'] and e8==old['E8'] and abs(s['shape']-old['shape'])<1e-9;other=old
   else:other=joins[src].get(key(q,src));assert other is not None
   vals=other.get('values',other)
   if 'S2' in vals:assert vals['S2']==s2
   if 'E8' in vals:assert vals['E8']==e8
   b=vals.get('b');c6=vals.get('C6');corner=b>=110.904 and s2<=66 if b is not None else None;triple=corner and c6>=32.5091324 if c6 is not None and corner is not None else None;oc=triple and e8 is not None and e8<=.227 if triple is not None else None
   identity=hashlib.sha256(json.dumps(q['S'],separators=(',',':')).encode()).hexdigest();duplicates[identity].append([name,q['trial']]);sourcehash=q.get('source_hash') or q.get('base_source_hash');
   if sourcehash:srcids[sourcehash].append([name,q['trial']])
   lang=q.get('language') or q.get('book',{}).get('language');z={'cohort':name,'trial':q['trial'],'language':lang,'counts':bins(c),'opportunities':bins(n),'shape':s['shape'],'inside':s['inside'],'S2':s2,'E8':e8,'corner':corner,'triple':triple,'onset_corner':oc};groups[name].append(z);outrows.append(z)
   # Accumulate independently counted all-row integers, with a distinct loop.
   ci,ni=independent(q['S']);assert c==ci and n==ni
 expected={'O3':256,'O1':256,'Hb':256,'TC':256,'UR':256,'TB3':256,'TB6':256,'T0':32};report={}
 for name,want in expected.items():
  a=groups[name];assert len(a)==want;v=sorted(z['shape'] for z in a);cs=[sum(z['counts'][i] for z in a) for i in range(5)];ns=[sum(z['opportunities'][i] for z in a) for i in range(5)];sh=shape.calculate(cs,ns);lower=sum(x<=shape.EYE['shape'] for x in v);ties=sum(x==shape.EYE['shape'] for x in v)
  splits={}
  for lang in ('en','fi'):
   x=[z for z in a if z['language']==lang]
   if len(x)>=32:splits[lang]={'n':len(x),'median':statistics.median(z['shape'] for z in x),'lower_numerator':1+sum(z['shape']<=shape.EYE['shape'] for z in x),'hits':sum(z['inside'] for z in x)}
   else:splits[lang]={'n':len(x),'status':'unavailable/small'}
  report[name]={'n':len(a),'missing':want-len(a),'median':statistics.median(v),'central95':[v[math.ceil(.025*len(a))-1],v[math.ceil(.975*len(a))-1]],'ranks':[math.ceil(.025*len(a)),math.ceil(.975*len(a))],'shape_hits':sum(z['inside'] for z in a),'eye_lower_rank':[1+lower,len(a)+1],'eye_ties':ties,'counts':cs,'opportunities':ns,'R_early':sh['R_early'],'R_flat':sh['R_flat'],'S2_median':statistics.median(z['S2'] for z in a),'E8_median':statistics.median(z['E8'] for z in a if z['E8'] is not None),'corner':sum(z['corner'] is True for z in a),'triple':sum(z['triple'] is True for z in a),'onset_corner':sum(z['onset_corner'] is True for z in a),'language':splits}
 dump('COHORTS.json',report);dump('VALIDATION.json',{'utc':now(),'all_row_independent_64_integers':'PASS','independent_score_counts':dict(checks),'anchors_all_saved_64_S2_E8_D66':'PASS','duplicate_ciphertext_groups':[v for v in duplicates.values() if len(v)>1],'duplicate_recorded_source_hash_groups':[v for v in srcids.values() if len(v)>1],'source_identity_limit':'only recorded source_hash/base_source_hash fields; missing identities cannot be ruled out','score_joins':'complete cohort-specific id/trial; Hb trial+weight, TC trial+level','eye_ties_exact_float':True})
 with (OUT/'generated/scores.jsonl').open('w') as f:
  for z in outrows:f.write(json.dumps(z,separators=(',',':'))+'\n')
if __name__=='__main__':
 {'precheck':precheck,'census':census}[sys.argv[1]]()
