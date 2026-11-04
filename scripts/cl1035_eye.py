import sys;sys.dont_write_bytecode=True
from cl1035_calls import *
from cl1035_nulls import null
from concurrent.futures import ThreadPoolExecutor
import collections,threading
RUNGS=[16,12,8]
def freeze():
 clock('stage1_freeze')
 pins=read(R/'PINS1035.json');mp=next(x for x in pins['files']if x['path'].endswith('EYE_MENU_A27.json'));assert sha(mp['path'])==mp['sha256'];menu=read(mp['path'])
 full=[e for e in menu['real']if e['eligible']]+menu['D1'];short=[e for e in menu['real']if list(map(len,e['prefixes']))==[24,24,0,0,0,0,0,0,0]]
 assert len(full)==1534 and len(short)==512
 menus=[]
 for rung in RUNGS:
  dedup={}
  for kind,entries in [('full',full),('short48',short)]:
   for j,e in enumerate(entries):
    pref=[s[:min(rung,n)]for s,n in zip(e['prefixes'],SHAPE)];sig=tuple(pref)
    if sig not in dedup:dedup[sig]=dict(entry=len(dedup),prefixes=pref,ids=[],menu_kinds=[])
    dedup[sig]['ids'].append(e.get('id',str(j)));dedup[sig]['menu_kinds'].append(kind)
  p=G/f'CENSUS_MENU_{rung}.json';write(p,dict(rung=rung,entries=list(dedup.values()),full_entries=1534,short_entries=512));menus.append(dict(rung=rung,entries=len(dedup),menu=pin(p)))
 write(R/'CENSUS_PROTOCOL1035.json',dict(status='FROZEN_BEFORE_ANY_EYE_READ',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),menus=menus,rung_order=RUNGS,order='at each rung six exposed true-root checks,20priced nulls,all remaining nulls,then Eye;descend only if all Eye entries dead',menu_source=mp,source_receipt=pin(H19/'EYE_A27.json'),binary=pin(G/'root_engine'),independent992=pin(G/'independent992'),eye_packet_sha256=pins['eye_packet_sha256_from_committed_metadata'],framing_metadata=pins['framing_metadata'],alphabet=ALPH,keywords=531441,null_seeds='1035900000+4*j+i;global j=rung_index*2046+entry',null_price='first20 per rung i0 included once;4nulls per entry if projected<=25machine minutes else1',null_law='unchanged959/947 original151letter protected borders and isomorphs;independent certificate checks',null_sources=[pin(ROOT/'scripts/cl1035_nulls.py'),pin(ROOT/'scripts/cl1035_null_kernel.cpp'),pin(ROOT/'scripts/cl1035_null_detect.cpp')],signal_rule='one-sided exact Fisher test Eye over null survival;p<0.01;Bonferroni3rungs also required for SIGNAL;sole statistical SIGNAL rule',related_entries='Related truncated entries are deduplicated; matched null conditioning makes this a conservative screen for excess survival, not an independent-population model; Fisher p remains a conditional diagnostic with menu dependence disclosed.',output_schema='entry aliases,kind,surviving keyword counts and IDs only;no naming,language,fitting or key output',any_complete='Stop all science on complete root or independent key and start Tier2',independent='25deadEye+25deadnull plus up to50survivors;unchanged992 full solve for dead;independent992-derived necessary-condition census for all checked entries',selection='L_eye=first rung with any surviving Eye entry;shorter rungs not run;fallback16if none',workers=2))
 print('FROZEN_MENUS',[(x['rung'],x['entries'])for x in menus],flush=True)
def independent(name,p):
 d=[p['n'],p['a'],len(p['ct']),60,1,0]
 for v in p['dom']:d +=[len(v),*v]
 d+=p['q']
 for c,r in zip(p['ct'],p['cr']):d +=[len(c),len(r),*c,*r]
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(' '.join(map(str,d))+'\n');start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'independent992')],stdin=fi,stdout=fo,check=True,timeout=80)
 out=[json.loads(v)for v in op.read_text().splitlines()];x=dict(name=name,input=pin(ip),output=pin(op),summary=out[-1],wall_seconds=time.monotonic()-start)
 with(G/'INDEPENDENT_CALLS1035.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 if len(out)>1:write(R/'TIER2_STOP1035.json',dict(reason='Independent complete puzzle key',call=x));raise RuntimeError('TIER2_COMPLETE_KEY_STOP')
 return x

def run():
 clock('stage1_census_start');f=read(R/'CENSUS_PROTOCOL1035.json');assert sha(G/'root_engine')==f['binary']['sha256']
 pp=L3/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
 if not pp.exists():pp=L1/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
 assert sha(pp)==f['eye_packet_sha256'];raw=pp.read_bytes();(G/'EYE_INPUT1035.json').write_bytes(raw);parent=json.loads(raw)['ciphertext'];assert sum(map(len,parent))==1027
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1035_null_kernel.cpp'),str(ROOT/'scripts/cl1035_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
 rungs=[];selected=None
 for ri,menu in enumerate(f['menus']):
  rung=menu['rung'];clock('stage1_rung_start',rung=rung);entries=read(menu['menu']['path'])['entries'];count=len(entries)
  checks=[]
  for i in range(6):
   p,ans=exposed(i);p['cr']=[c[:min(rung,n)]for c,n in zip(p['cr'],SHAPE)];x=census(f'truthroot_{rung}_{i}',p);w=read(ans)['w'];wid=0
   for v in w:wid=wid*27+v
   assert wid in x['summary']['survivor_ids'],('TRUE_ROOT_DROPPED',rung,i)
   checks.append(dict(plant=i,true_id=wid,count=len(x['summary']['survivor_ids']),call=x))
  write(R/f'TRUE_ROOTS_{rung}_1035.json',dict(status='PASS',checks=checks))
  results=[];priced=[];stop=threading.Event()
  def work(item):
   if stop.is_set():return None
   j,i=item;e=entries[j];cr=[[ALPH.index(c)for c in s]for s in e['prefixes']];began=time.monotonic();ct=parent
   if i>=0:
    ct,cert=null(parent,1035900000+4*(ri*2046+j)+i);write(G/f'eye_null_{rung}_{j}_{i}.json',dict(ciphertext=ct,certificate=cert))
   x=census(f'census_{rung}_{j}_{i}',default(ct,cr));s=x['summary']
   if s['root_complete']:
    stop.set();write(R/'TIER2_STOP1035.json',dict(reason='Census complete root',call=x));raise RuntimeError('TIER2_COMPLETE_ROOT_STOP')
   row=dict(rung=rung,entry=j,ids=e['ids'],menu_kinds=e['menu_kinds'],kind='parent'if i<0 else'null'+str(i),surviving_keyword_count=len(s['survivor_ids']),surviving_keyword_ids=s['survivor_ids']);return row,x,time.monotonic()-began
  def consume(items,price=False):
   with ThreadPoolExecutor(max_workers=2)as pool:
    for result in pool.map(work,items):
     if result is None:continue
     row,x,wall=result;results.append(row)
     if price:priced.append(wall)
     with(G/'EYE_CENSUS_JOURNAL1035.jsonl').open('a')as o:o.write(json.dumps(dict(row=row,call=x,total_wall_seconds=wall))+'\n')
     if len(results)%200==0:clock('stage1_progress',rung=rung,entries=len(results))
  consume([(j,0)for j in range(min(20,count))],True);mean=sum(priced)/len(priced);project=mean*count*4/60;nc=1 if project>25 else 4
  write(R/f'NULL_PRICE_{rung}_1035.json',dict(measured=len(priced),mean_machine_seconds=mean,four_per_entry_projected_machine_minutes=project,nulls_per_entry=nc,pricing_included=True));print('NULL_PRICE',rung,project,nc,flush=True)
  consume([(j,i)for j in range(count)for i in range(nc)if not(i==0 and j<len(priced))]);clock('stage1_nulls_complete',rung=rung,null_entries=len(results))
  consume([(j,-1)for j in range(count)])
  rows=sorted(results,key=lambda r:(r['kind'],r['entry']));out=G/f'CENSUS_ENTRIES_{rung}_1035.jsonl';out.write_text(''.join(json.dumps(r,separators=(',',':'))+'\n'for r in rows))
  index=R/f'CENSUS_COUNTS_{rung}_1035.jsonl';index.write_text(''.join(json.dumps({k:v for k,v in r.items()if k!='surviving_keyword_ids'},separators=(',',':'))+'\n'for r in rows))
  eye=[r for r in rows if r['kind']=='parent'];nulls=[r for r in rows if r['kind']!='parent'];ea=sum(bool(r['surviving_keyword_count'])for r in eye);na=sum(bool(r['surviving_keyword_count'])for r in nulls)
  from scipy.stats import fisher_exact
  table=[[ea,len(eye)-ea],[na,len(nulls)-na]];fish=fisher_exact(table,alternative='greater');p=float(fish.pvalue)
  row=dict(rung=rung,eye_dead=len(eye)-ea,eye_alive=ea,null_dead=len(nulls)-na,null_alive=na,entries=count,nulls_per_entry=nc,eye_distribution=dict(collections.Counter(r['surviving_keyword_count']for r in eye)),null_distribution=dict(collections.Counter(r['surviving_keyword_count']for r in nulls)),signal=dict(table=table,one_sided_p=p,three_rung_adjusted_p=min(1.,3*p),signal=p<.01 and 3*p<.01),full_survivor_list=pin(out),language_calls=0,key_outputs=0)
  rungs.append(row)
  if ea:selected=rung
  write(R/'EYE_CENSUS1035.json',dict(status='COMPLETE'if ea or rung==8 else'RUNNING',rungs=rungs,l_eye=selected,fallback_rung=16 if selected is None else None))
  clock('stage1_rung_complete',rung=rung,eye_alive=ea,null_alive=na)
  if ea:break
 clock('stage1_enumeration_complete',l_eye=selected)
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
