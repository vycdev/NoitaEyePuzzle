import sys;sys.dont_write_bytecode=True
"""One frozen Eye run per passed alphabet; four null menus must finish first."""
from lg1013_run import *
from lg1013_batch import Batch
import shutil,collections

def prepare():
 clock('eye_helpers_prepare_begin');pins=[]
 source=(ROOT/'scripts/efrt959_nulls.py').read_text().replace('from efrt959_common import *','from lg1013_common import *').replace('from efrt959_frame import NAMES,LENGTHS,lcp',"NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']\nLENGTHS=L\ndef lcp(a,b):\n return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))")
 p=ROOT/'scripts/lg1013_eye_nulls.py';p.write_text('import sys;sys.dont_write_bytecode=True\n'+source)
 for family,files in [('947',['a27_eye947_null759.cpp','a27_eye947_detect759.cpp']),('942',['a30_speed942_null759.cpp','a30_speed942_detect759.cpp'])]:
  subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',*[str(ROOT/'scripts'/f)for f in files],'-o',str(G/f'null_{family}.dylib')],check=True)
  pins.extend(dict(path=str(ROOT/'scripts'/f),sha256=sha(ROOT/'scripts'/f))for f in files);pins.append(dict(path=str(G/f'null_{family}.dylib'),sha256=sha(G/f'null_{family}.dylib')))
 old=LANE2/'results/marathon74_gates_1014_20261104';scorer=read(ROOT/'results/marathon74_gates_1014_20261104/SCORER1014.json')
 for bid in [11,84]:
  src=old/f'generated/books/text{bid}.txt';assert sha(src)==next(x['sha256']for x in scorer['sources']if x['book']==bid);dest=G/f'books/text{bid}.txt';shutil.copyfile(src,dest);pins.append(dict(path=str(dest),sha256=sha(dest)))
 src=old/'generated/lm27.npy';assert sha(src)==scorer['lm_sha256'];shutil.copyfile(src,G/'lm27.npy');pins.append(dict(path=str(G/'lm27.npy'),sha256=sha(G/'lm27.npy')))
 v=(ROOT/'scripts/m74g_1014_v3.py').read_text().replace('from m74g_1014_common import *','from lg1013_common import *\nimport collections\nOFF=[sum(L[:i])for i in range(9)]')
 start=v.index('        doc=(ROOT/');end=v.index('        _MODEL=',start)
 rules=dict(base904={'27':dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399)},word_order={'27':dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989)})
 v=v[:start]+'        rules='+repr(rules)+'\n'+v[end:];path=ROOT/'scripts/lg1013_v3.py';path.write_text('import sys;sys.dont_write_bytecode=True\n'+v)
 model=load_module(path,'v3_1013');text=(G/'books/text11.txt').read_text();offsets=[sum(L[:i])for i in range(9)];pt=[[ALPH[27].index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(offsets,L)];a,b=model.features(pt),model.independent_features(pt)
 for k in a:
  assert a[k]==b[k]if isinstance(a[k],bool)else abs(a[k]-b[k])<1e-7,(k,a[k],b[k])
 write(R/'EYE_HELPERS1013.json',dict(status='PASS',pins=pins,null_wrapper_sha256=sha(p),readability_source_sha256=sha(path),control=a,independent=b,rule='Exact frozenA27v3thresholds from the hash-pinned1014source/validated scorer; no long-job-copy path opened; A30transliteration report-only.'))
 clock('eye_helpers_prepare_complete')

def run():
 clock('stage5_begin');gate=read(R/'GATE_RESULTS1013.json');passed=[g for g in gate['grades']if g['verdict']=='PASS'];assert passed
 f=read(R/'EYE_RUN_FREEZE1013.json')
 if(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+330>10500:
  write(R/'REQUEST_DRAFT_1013.json',dict(submitted=False,status='NOT_STARTED_TIME',protocol_sha256=sha(R/'EYE_RUN_FREEZE1013.json'),passed_alphabets=[g['A']for g in passed],per_alphabet_cap_seconds=2400,per_entry_cap_seconds=300,measured_price_sha256=sha(R/'PRICE1013.json'),kill_resume_sha256=sha(R/'KILL_RESUME1013.json'),resume='Start the frozen nulls-first pipeline; no Eye input array was parsed and no actual-input call occurred.',menus=f['menus']))
  write(R/'EYE_RESULTS1013.json',dict(status='NOT_STARTED_TIME',calls=0,actual_parent_calls=0,null_calls=0,keys=0,caps=0,alerts=[],packet_read=False,requests_submitted=False));clock('stage5_not_started_time');return
 helper=load_module(ROOT/'scripts/lg1013_eye_nulls.py','eye_null1013');v3=load_module(ROOT/'scripts/lg1013_v3.py','eye_v3_1013');parent_path=ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json';raw=parent_path.read_bytes();assert hashlib.sha256(raw).hexdigest()==f['packet_sha256'];(G/'EYE_INPUT1013.json').write_bytes(raw);parent=json.loads(raw)['ciphertext'];assert list(map(len,parent))==L and set(flatten(parent))==set(range(83));assert all(a!=b for row in parent for a,b in zip(row,row[1:]));records=[];certs=[];alerts=[];all_summaries=[]
 for g in passed:
  A=g['A'];j=int(A==30);plan=next(x for x in f['selected']if x['A']==A);shape=plan['shape'];start=time.monotonic();absolute=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();remaining_global=10500-absolute;deadline=time.monotonic()+min(2400,max(0,remaining_global));menus=read(G/f'EYE_MENU_A{A}.json');entries=[dict(**r,kind='real')for r in menus['real']if r['eligible']]+[dict(**r,kind='D1')for r in menus['D1']];entries=entries if any(shape)else[dict(id='crib_free',prefixes=['']*9,kind='crib_free')]
  nulls=[]
  for k in range(4):
   null,cert=helper.generate(parent,1013900000+4*j+k,'947'if A==27 else'942');assert cert['label']=='NULL_CERTIFIED';nulls.append(null);write(G/f'EYE_A{A}_null{k}.json',dict(ciphertext=null,certificate=cert));certs.append(dict(A=A,index=k,seed=1013900000+4*j+k,path=str(G/f'EYE_A{A}_null{k}.json'),sha256=sha(G/f'EYE_A{A}_null{k}.json')))
  blocked=False;position=[]
  with Batch(A)as batch:
   for kind,ct in [(f'null{k}',n)for k,n in enumerate(nulls)]+[('parent',parent)]:
    if blocked:position.append(dict(kind=kind,next_index=0,status='NOT_RUN_NULL_PREREQUISITE'));continue
    next_index=0;status='EMPTY'
    for index,e in enumerate(entries):
     if time.monotonic()+330>deadline:status='INCOMPLETE_TIME';blocked=True;next_index=index;break
     cr=[[ALPH[A].index(c)for c in s]for s in e['prefixes']];p=default(ct,cr,A,cap=300,limit=1);p['seed']=1013051000+100*j+index;name=f'eye_A{A}_{kind}_{index:05d}';hs,s=batch.solve(name,p,g['arm']);all_summaries.append(s);r=dict(name=name,A=A,kind=kind,entry=index,entry_kind=e['kind'],status=s['status'],keys=s['keys'],seconds=s['wall_seconds']);records.append(r);next_index=index+1;write(G/f'EYE_PROGRESS_A{A}.json',dict(kind=kind,next_index=next_index,output_sha256=s['output_sha256']));
     with(G/f'EYE_JOURNAL_A{A}.jsonl').open('a')as journal:journal.write(canon(r)+'\n')
     if hs:
      text=verify(hs[0],p);assert text is not None
      if kind!='parent':status='NULL_KEY';blocked=True;break
      projected=[[ALPH[27].index(ALPH[A][a].translate(str.maketrans({'ä':'a','ö':'o','å':'a'})))for a in row]for row in text];score=v3.features(projected);ind=v3.independent_features(projected)
      for key in score:assert score[key]==ind[key]if isinstance(score[key],bool)else abs(score[key]-ind[key])<1e-7
      alert=dict(A=A,key=hs[0],text=[''.join(ALPH[A][a]for a in row)for row in text],v3=score,physical_reencryption=True,rule='A4reader/complement rank rotations; emit then advance/update; reset each body',protocol_commit=read(R/'GATE_PUBLISHED1013.json')['commit']);alerts.append(alert);write(G/f'ALERT_A{A}.json',alert);status='PARENT_KEY';blocked=True;break
     if s['status']!='EMPTY':status='NULL_CAP'if kind!='parent'else'PARENT_CAP';blocked=True;break
    position.append(dict(kind=kind,next_index=next_index,total_entries=len(entries),status=status))
  queue=dict(A=A,submitted=False,positions=position,uncalibrated_menu_entries=menus['real'].__len__()-sum(r['eligible']for r in menus['real']),cap_seconds=300,remaining_budget_upper_seconds=sum(max(0,r['total_entries']-r['next_index'])*300 for r in position if'total_entries'in r),measured_calls=sum(r['A']==A for r in records),measured_empty_seconds_summary=dict(count=sum(r['A']==A and r['status']=='EMPTY'for r in records),max=max((r['seconds']for r in records if r['A']==A and r['status']=='EMPTY'),default=None)),resume='Only untouched entries; completed or capped entries never retried; any interrupted entry remainsUNKNOWN.',kill_resume_control_sha256=sha(R/'KILL_RESUME1013.json'))
  write(R/f'REQUEST_DRAFT_1013_A{A}.json',queue)
  if alerts:break
 write(G/'EYE_OUTPUT_SEAL_FULL1013.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in all_summaries]));write(R/'EYE_OUTPUT_SEAL1013.json',dict(path=str(G/'EYE_OUTPUT_SEAL_FULL1013.json'),sha256=sha(G/'EYE_OUTPUT_SEAL_FULL1013.json'),calls=len(all_summaries)));write(G/'EYE_CALLS1013.json',records);write(R/'EYE_RESULTS1013.json',dict(calls=len(records),call_records_path=str(G/'EYE_CALLS1013.json'),call_records_sha256=sha(G/'EYE_CALLS1013.json'),null_certificates=certs,alerts=alerts,actual_parent_calls=sum(r['kind']=='parent'for r in records),null_calls=sum(r['kind']!='parent'for r in records),keys=sum(r['keys']for r in records),caps=sum(r['status']=='UNKNOWN'for r in records),requests_submitted=False));clock('stage5_complete',parent_calls=sum(r['kind']=='parent'for r in records),alerts=len(alerts))
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
