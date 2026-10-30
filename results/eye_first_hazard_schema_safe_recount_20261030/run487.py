#!/usr/bin/env python3
import copy, datetime, hashlib, itertools, json, os, sys, time
from pathlib import Path
import recount487 as r
P=Path(__file__).resolve().parent; G=P/'generated'; W=Path('results/eye_leave_one_message_out_20261029')
PINS={'MASKS.json':'44046f81ba5291c5c505eb277430a740a99356686367fce977dbc8362fd8e0f6','PASSAGES.json':'443c80514bbf1dffd6b904c630d95fc7e4b4e190215cc56df778a3a7bf2c7a5e','FIXED_MASK_FREEZE.json':'02ada071ad997e2d7a7a1715b425beac8e01363781313b83e5168428ac10cddf','GENERATED_MANIFEST.json':'0b3a889c1503a7c2a8968ba79f550e9c219c99828b06efbef84f7f32425ffa53'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,x):r.dump(p,x)
def checkpoint(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':utc(),'monotonic':time.monotonic()})+'\n')
def loadw():
 for n,h in PINS.items():assert sha(W/n)==h
 return json.loads((W/'PASSAGES.json').read_bytes()),json.loads((W/'MASKS.json').read_bytes())
def witnesses(b,p):
 assert len(p)==18 and [x['id'] for x in p]==[f'P{k:02}' for k in range(1,19)]
 assert len({(x['i'],x['j'],x['start'],x['other_start'],x['length']) for x in p})==18
 return r.masks(b,p,True)
def source(b):
 return {'metadata':{'fixture':'synthetic'},'messages':{r.LONG[i]:{'engine_id':i,'side':'east' if r.LONG[i].startswith('east') else 'west','ordinal':int(r.LONG[i][-1]),'values':[42]+b[i], 'rows':[[0,1]],'rendered_stream':'synthetic','trigrams':[]} for i in reversed(range(9))}}
def export(b):
 ps=[]
 for k,(i,j) in enumerate(list(itertools.combinations(range(9),2))[:18]):
  a=74+k%8; c=85+k%8; L=3; pairs=list(zip(b[i][a:a+L],b[j][c:c+L])); arrows=sorted(set(pairs)); assert len({x for x,y in arrows})==len(arrows)==len({y for x,y in arrows})
  ps.append(dict(id=f'P{k+1:02}',i=i,j=j,start=a,end=a+L,other_start=c,other_end=c+L,offset=c-a,length=L,arrows=[list(x) for x in arrows],distinct=len(arrows),literal_equalities=sum(x==y for x,y in pairs)))
 return ps
def route(b,p,dest):
 dest.mkdir(parents=True,exist_ok=False); ep=witnesses(b,p); x=r.compute(b,ep,'direct'); y=r.compute(b,ep,'list'); assert x==y
 write(dest/'counts.json',x);(dest/'report.md').write_text(r.report(x));return x
def compare(x,claims):return {k:{'computed':x[0]['summary'][k],'claimed':v,'equal':x[0]['summary'][k]==v} for k,v in claims.items()}
def pilot():
 checkpoint('pilot start');t=time.monotonic(); b=[[0]+[i+1]*(n-1) for i,n in enumerate(r.LENGTHS)]
 for i,k in enumerate([1,4,5,8,9,32,33,64],1):b[i][1+k]=b[0][1+k]
 b[1][60]=b[0][60]
 obj=source(b);p=export(b); write(G/'synthetic_input.json',{'source':obj,'passages':p}); q=json.loads((G/'synthetic_input.json').read_bytes());b=r.project(q['source']); p=q['passages'];assert [a['first_lag'] for a in r.compute(b,witnesses(b,p),'direct')[0]['pairs'][:8]]==[1,4,5,8,9,32,33,64]
 # Adapter rejection controls include canonical aliases, identity and strict numeric typing.
 tests={}
 for name in ['missing','short_only','duplicate_alias','engine','bool','length','side']:
  z=copy.deepcopy(obj)
  if name=='missing':del z['messages']['east1']
  if name=='short_only':z['messages']={r.N[i]:z['messages'][n] for i,n in enumerate(r.LONG)}
  if name=='duplicate_alias':z['messages']['west1']['id']='E1'
  if name=='engine':z['messages']['east1']['engine_id']=1
  if name=='bool':z['messages']['east1']['values'][3]=True
  if name=='length':z['messages']['east1']['values'].pop()
  if name=='side':z['messages']['east1']['side']='west'
  try:r.project(z)
  except (AssertionError,KeyError):tests[name]=True
  else:raise AssertionError(name)
 a=route(b,p,G/'synthetic_output');write(G/'synthetic_projection.json',b);write(G/'synthetic_witnesses.json',p)
 assert [len(a[i]['pair_set']) for i in (0,3,6)]==[36,35,21];assert any(x['censor_reason']=='lag64' for x in a[0]['pairs']);assert a[8]['masks'][2] and any(x['i']==0 and x['j']==2 for x in p)
 mock=compare(a,{'h1_4':a[0]['summary']['h1_4'],'h5_8':'5/124','H':None});assert mock['h1_4']['equal'] and not mock['h5_8']['equal'];claims=[{'setting':'FULL/none','source':'artificial','exact':{'h1_4':a[0]['summary']['h1_4'],'h5_8':'5/124'},'rounded':{}}];write(G/'synthetic_output'/'comparison.json',comparison(a,claims))
 bb=json.loads((G/'synthetic_projection.json').read_bytes()); ww=json.loads((G/'synthetic_witnesses.json').read_bytes()); witnesses(bb,ww)
 independent=[set() for _ in range(9)]
 for item in ww:
  for i,start in ((item['i'],item['start']),(item['j'],item['other_start'])):
   for pos in range(start,start+item['length']):independent[i].add(pos)
 dest=G/'synthetic_rebuild';dest.mkdir(exist_ok=False);fresh=r.compute(bb,independent,'list');write(dest/'counts.json',fresh);(dest/'report.md').write_text(r.report(fresh));write(dest/'comparison.json',comparison(fresh,claims))
 for name in ['counts.json','report.md','comparison.json']:assert (G/'synthetic_output'/name).read_bytes()==(G/'synthetic_rebuild'/name).read_bytes()
 altered=copy.deepcopy(b);altered[1][2]=2;altered[1][6]=1; shifted=route(altered,export(altered),G/'shifted_output');assert shifted[0]['summary']['h1_4']!=a[0]['summary']['h1_4'] and shifted[0]['summary']['h5_8']!=a[0]['summary']['h5_8']
 # Witness identity, arrows and bounds independently tested for each of 18 records.
 reject=0
 for k in range(18):
  for field in ('id','arrows','end'):
   z=copy.deepcopy(p)
   if field=='id':z[k][field]='P00'
   if field=='arrows':z[k][field][0][1]=(z[k][field][0][1]+1)%83
   if field=='end':z[k][field]=10000
   try:witnesses(b,z)
   except (AssertionError,IndexError):reject+=1
   else:raise AssertionError((k,field))
 assert reject==54
 # Semantic verification of rehashed mutations, using the unmodified source as authority.
 mutations=[]
 for field in ('body','identity','witness','mask','event','risk','censor','denominator','comparison','prose'):
  bb=copy.deepcopy(b);pp=copy.deepcopy(p);aa=copy.deepcopy(a);report=r.report(a); cc=copy.deepcopy(mock)
  if field=='body':bb[1][2]=2
  if field=='identity':aa[0]['pairs'][0]['pair'][0]='W1'
  if field=='witness':pp[0]['arrows'][0][1]+=1
  if field=='mask':aa[0]['masks'][0].append(1)
  if field=='event':aa[0]['lags'][0]['events']+=1
  if field=='risk':aa[0]['lags'][0]['risk']+=1
  if field=='censor':aa[0]['pairs'][0]['censor_reason']='endpoint'
  if field=='denominator':aa[0]['summary']['early_risk']+=1
  if field=='comparison':cc['h1_4']['equal']=False
  if field=='prose':report+='corrupt\n'
  digest=hashlib.sha256(json.dumps([bb,pp,aa,report,cc],sort_keys=True).encode()).hexdigest()
  try:
   assert bb==b;ee=witnesses(bb,pp);expected=r.compute(bb,ee,'list');assert aa==expected and report==r.report(expected) and cc==compare(expected,{'h1_4':a[0]['summary']['h1_4'],'h5_8':'5/124','H':None})
  except AssertionError:mutations.append([field,digest])
  else:raise AssertionError(field)
 # Explicit censor and masked-event controls.
 mask=[set() for _ in b];mask[0].add(2);m=r.compute(b,mask,'list')[2]['pairs'][0];assert m['physical_first_masked'] and m['later_replacement'] and m['first_lag']==59
 full=[set(range(len(x))) for x in b];u=r.compute(b,full,'list')[2]['summary'];assert u['H_undefined_reason']=='zero early risk'
 empty=[dict(lag=i,events=0,risk=1) for i in range(1,65)];assert r.summary(empty)['H_undefined_reason']=='zero early hazard';empty[4:8]=[dict(lag=i,events=0,risk=0) for i in range(5,9)];assert r.summary(empty)['H_undefined_reason']=='zero late risk'
 special=[[0,1],[0,1],[9,2],[0,3],[0],[0,4,7],[0,5,8],[0,6,9],[0,7,10]];s=r.compute(special,[set() for _ in b],'direct')[0]['pairs'];assert [s[i]['censor_reason'] for i in range(3)]==['no_fork_before_endpoint','zero_lcp','endpoint']
 receipt={'utc':utc(),'seconds':time.monotonic()-t,'adapter_rejections':tests,'witness_mutations':reject,'semantic_mutations':mutations,'original':a[0]['summary'],'shifted':shifted[0]['summary'],'pair_counts':[36,35,21],'empty_rebuild':'byte equal','mock_comparison':mock,'target_reads':0};write(P/'SYNTHETIC.json',receipt);checkpoint('pilot complete');return receipt
def geometry(b):
 prefix=[]
 for i in range(9):
  ds=[]
  for j in range(9):
   if i==j:continue
   d=0
   while d<min(len(b[i]),len(b[j])) and b[i][d]==b[j][d]:d+=1
   ds.append(d)
  prefix.append(max(ds))
 assert prefix==[24,24,24,5,9,5,20,20,20],prefix
 return prefix
def target():
 checkpoint('target start'); p,masked=loadw(); marker=G/'READ_ONCE.marker'
 with marker.open('x') as f:f.write(utc()+' exclusive marker; next operation is the sole original target read\n')
 raw=Path('data/derived/messages.json').read_bytes()
 with (G/'target_bytes.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 write(P/'READ_STATUS.json',{'utc':utc(),'read_count':1,'cache':'generated/target_bytes.json','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'state':'cached before authentication'})
 try:
  assert len(raw)==834847 and hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
  b=r.project(json.loads(raw));write(G/'projection.json',b)
  geometry(b);ep=witnesses(b,p);assert masked[0]['selector']=='full';assert all(sorted(ep[i])==masked[0]['original_endpoint_mask'][str(i)] for i in range(9))
  a=r.compute(b,ep,'direct');assert a==r.compute(b,ep,'list');write(P/'COUNTS.json',a);(P/'TABLE.md').write_text(r.report(a))
  write(P/'SEAL.json',{'utc':utc(),'counts_sha256':sha(P/'COUNTS.json'),'table_sha256':sha(P/'TABLE.md'),'read_count':1,'witnesses':18,'endpoint_masks_match':True,'lengths':[len(x) for x in b]})
  write(P/'READ_STATUS.json',{'utc':utc(),'read_count':1,'state':'sealed','cache':'generated/target_bytes.json','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()});checkpoint('target sealed')
 except Exception as e:
  write(P/'FAILED_CONTROL.json',{'utc':utc(),'stage':'target authentication or semantic validation','exception':repr(e),'cache_preserved':True,'read_count':1});checkpoint('FAILED_CONTROL');raise
def comparison(rows,claims):
 result=[]
 for claim in claims:
  selected=[x for x in rows if x['setting']==claim['setting']];assert len(selected)==1
  got=selected[0]['summary'];entry={'setting':claim['setting'],'source':claim['source'],'checks':{}}
  for key,value in claim['exact'].items():entry['checks'][key]={'historical':value,'recount':got[key],'equal':got[key]==value}
  for key,value in claim['rounded'].items():
   from fractions import Fraction
   f=got[key];entry['checks'][key]={'historical_rounded':value,'recount':f,'compatible':f is not None and format(float(Fraction(f)),'.'+str(len(value.split('.')[1]))+'f')==value}
  result.append(entry)
 return result
def rebuild():
 checkpoint('rebuild start');assert (P/'SEAL.json').exists(); p,m=loadw();b=json.loads((G/'projection.json').read_bytes());geometry(b);ep=witnesses(b,p);assert all(sorted(ep[i])==m[0]['original_endpoint_mask'][str(i)] for i in range(9))
 independent=[set() for _ in range(9)]
 for q in p:
  for i,start in ((q['i'],q['start']),(q['j'],q['other_start'])):
   for pos in range(start,start+q['length']):independent[i].add(pos)
 assert independent==ep
 dest=G/'target_rebuild';dest.mkdir(exist_ok=False)
 fresh=r.compute(b,independent,'list');write(dest/'COUNTS.json',fresh);(dest/'TABLE.md').write_text(r.report(fresh));claims=json.loads((P/'COMPARISON_CLAIMS.json').read_bytes());write(dest/'COMPARISON.json',comparison(fresh,claims))
 for name in ('COUNTS.json','TABLE.md','COMPARISON.json'):assert (dest/name).read_bytes()==(P/name).read_bytes(),name
 write(P/'REBUILD.json',{'utc':utc(),'status':'pass','source':'cached projection and pinned full-set witnesses','byte_equal':['COUNTS.json','TABLE.md','COMPARISON.json'],'all_settings':9,'all_witnesses':18});checkpoint('rebuild complete')
if __name__=='__main__':
 {'pilot':pilot,'target':target,'rebuild':rebuild}[sys.argv[1]]()
