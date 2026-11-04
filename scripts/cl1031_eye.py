import sys;sys.dont_write_bytecode=True
from cl1031_calls import *
from cl1031_nulls import null
from concurrent.futures import ThreadPoolExecutor
import collections,threading

def freeze():
 clock('stage3_freeze');ladder=read(R/'LADDER1031.json');assert ladder['status']=='PASS';best=ladder['r_star'];pins=read(R/'PINS1031.json');mp=next(x for x in pins['files']if x['path'].endswith('EYE_MENU_A27.json'));assert sha(mp['path'])==mp['sha256'];menu=read(mp['path'])
 entries=[e for e in menu['real']if e['eligible']]+menu['D1'];assert len(entries)==1534
 short=[e for e in menu['real']if list(map(len,e['prefixes']))==[24,24,0,0,0,0,0,0,0]];assert len(short)==512
 include48=any(r['rung']=='48'and r['passed']>=5 for r in ladder['rungs'])
 if include48:entries+=short
 dedup={}
 for j,e in enumerate(entries):
  prefixes=[s[:n]for s,n in zip(e['prefixes'],best['shape'])];assert list(map(len,prefixes))==best['shape'];sig=tuple(prefixes)
  if sig not in dedup:dedup[sig]=dict(entry=len(dedup),prefixes=prefixes,ids=[])
  dedup[sig]['ids'].append(e.get('id',str(j)))
 out=G/'CENSUS_MENU1031.json';write(out,dict(entries=list(dedup.values()),r_star=best,source=mp,initial_entries=len(entries),included_512=include48))
 write(R/'CENSUS_PROTOCOL1031.json',dict(status='FROZEN_BEFORE_ANY_EYE_READ',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),r_star=best,entry_count=len(dedup),initial_entries=len(entries),menu=pin(out),binary=pin(G/'root_engine'),source=pin(ROOT/'scripts/cl1031_roots.cpp'),eye_packet_sha256=pins['eye_packet_sha256_from_committed_metadata'],alphabet=ALPH,framing_metadata=pins['framing_metadata'],null_sources=[pin(ROOT/'scripts/cl1031_nulls.py'),pin(ROOT/'scripts/cl1031_null_kernel.cpp'),pin(ROOT/'scripts/cl1031_null_detect.cpp')],null_law='unchanged959/947law; fixed original151letter borders, body histograms, no doubles, forks and protected isomorphs/common permutation; independent certificate checks',keywords=531441,null_seeds='1031900000+4*j+i',null_price='first20 j0..19 i0; project4per entry from summed wall time including construction; if>40machine minutes select1else 4; pricing calls included once; no redraw',output_schema='entry id, aliases, kind, surviving root count and keyword IDs only; no naming, fitting, language or key output',order='all nulls first, then Eye parents',any_complete='any root_complete or independent key stops all further science and triggersTier2',independent='seed1031920000;25deadEye+25deadnull separate992 full domain60s, no language',scope='componentwise truncated frozen opening menu; a dead prefix remains dead under every componentwise extension, including its original151letter entry',fisher='report only; related entries and conditioned nulls not independent population samples',workers=2))
 clock('stage3_protocol_frozen',entries=len(dedup))

def independent(name,p):
 d=[p['n'],p['a'],len(p['ct']),60,1,0]
 for v in p['dom']:d +=[len(v),*v]
 d+=p['q']
 for c,r in zip(p['ct'],p['cr']):d +=[len(c),len(r),*c,*r]
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(' '.join(map(str,d))+'\n');start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'independent992')],stdin=fi,stdout=fo,check=True,timeout=80)
 out=[json.loads(v)for v in op.read_text().splitlines()];x=dict(name=name,input=pin(ip),output=pin(op),summary=out[-1],wall_seconds=time.monotonic()-start)
 with(G/'INDEPENDENT_CALLS1031.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 if len(out)>1:write(R/'TIER2_STOP1031.json',dict(reason='Independent complete puzzle key',call=x));raise RuntimeError('TIER2_COMPLETE_KEY_STOP')
 return x

def run():
 clock('stage3_census_start');f=read(R/'CENSUS_PROTOCOL1031.json');assert sha(G/'root_engine')==f['binary']['sha256']and sha(f['menu']['path'])==f['menu']['sha256'];entries=read(f['menu']['path'])['entries'];count=len(entries)
 pp=L3/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
 if not pp.exists():pp=L1/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
 assert sha(pp)==f['eye_packet_sha256'];raw=pp.read_bytes();(G/'EYE_INPUT1031.json').write_bytes(raw);parent=json.loads(raw)['ciphertext'];assert sum(map(len,parent))==1027
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1031_null_kernel.cpp'),str(ROOT/'scripts/cl1031_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
 results=[];priced=[];stop=threading.Event()
 def work(item):

  if stop.is_set():return None
  j,i=item;e=entries[j];cr=[[ALPH.index(c)for c in s]for s in e['prefixes']];began=time.monotonic();ct=parent
  if i>=0:
   ct,cert=null(parent,1031900000+4*j+i);write(G/f'eye_null_{j}_{i}.json',dict(ciphertext=ct,certificate=cert))
  x=census(f'census_{j}_{i}',default(ct,cr));s=x['summary']
  if s['root_complete']:stop.set();write(R/'TIER2_STOP1031.json',dict(reason='Census complete root',call=x));raise RuntimeError('TIER2_COMPLETE_ROOT_STOP')
  row=dict(entry=j,ids=e['ids'],kind='parent'if i<0 else'null'+str(i),surviving_keyword_count=len(s['survivor_ids']),surviving_keyword_ids=s['survivor_ids']);return row,x,time.monotonic()-began
 def consume(items,price=False):
  with ThreadPoolExecutor(max_workers=2)as pool:
   for result in pool.map(work,items):
    if result is None:continue
    row,x,wall=result
    results.append(row)
    if price:priced.append(wall)
    with(G/'EYE_CENSUS_JOURNAL1031.jsonl').open('a')as o:o.write(json.dumps(dict(row=row,call=x,total_wall_seconds=wall))+'\n')
    if len(results)%200==0:clock('stage3_progress',entries=len(results))
 consume([(j,0)for j in range(min(20,count))],True);mean=sum(priced)/len(priced);project=mean*count*4/60;nc=1 if project>40 else 4
 write(R/'NULL_PRICE1031.json',dict(measured=len(priced),mean_machine_seconds=mean,four_per_entry_projected_machine_minutes=project,nulls_per_entry=nc,pricing_included=True));print('NULL_PRICE',project,nc,flush=True)
 consume([(j,i)for j in range(count)for i in range(nc)if not(i==0 and j<len(priced))]);clock('stage3_nulls_complete',null_entries=len(results))
 consume([(j,-1)for j in range(count)])
 rows=sorted(results,key=lambda r:(r['kind'],r['entry']));payload=''.join(json.dumps(r,separators=(',',':'))+'\n'for r in rows);out=(R if len(payload.encode())<1000000 else G)/'CENSUS_ENTRIES1031.jsonl';out.write_text(payload);index=R/'CENSUS_COUNTS1031.jsonl';index.write_text(''.join(json.dumps({k:v for k,v in r.items()if k!='surviving_keyword_ids'},separators=(',',':'))+'\n'for r in rows));eye=[r for r in rows if r['kind']=='parent'];nulls=[r for r in rows if r['kind']!='parent'];ed=sum(not r['surviving_keyword_count']for r in eye);nd=sum(not r['surviving_keyword_count']for r in nulls)
 from scipy.stats import fisher_exact
 table=[[ed,len(eye)-ed],[nd,len(nulls)-nd]];fish=fisher_exact(table);write(R/'EYE_CENSUS1031.json',dict(status='COMPLETE',r_star=f['r_star'],eye_dead=ed,eye_alive=len(eye)-ed,null_dead=nd,null_alive=len(nulls)-nd,eye_distribution=dict(collections.Counter(r['surviving_keyword_count']for r in eye)),null_distribution=dict(collections.Counter(r['surviving_keyword_count']for r in nulls)),fisher_report_only=dict(table=table,p=float(fish.pvalue),odds_ratio=str(fish.statistic)),full_survivor_list=pin(out),language_calls=0,key_outputs=0,scope=f['scope']))
 rng=random.Random(1031920000);sample=rng.sample([r for r in eye if not r['surviving_keyword_count']],25)+rng.sample([r for r in nulls if not r['surviving_keyword_count']],25)
 def check(r):
  if stop.is_set():return None
  j=r['entry'];i=-1 if r['kind']=='parent'else int(r['kind'][4:]);p=historical(G/'inputs'/f'census_{j}_{i}.in');
  try:x=independent(f'independent_{j}_{i}',p)
  except RuntimeError:stop.set();raise
  s=x['summary'];assert s['status']=='EMPTY'and s['keys']==0 and s['keywords_finished']==531441;return dict(entry=j,kind=r['kind'],call=x)
 with ThreadPoolExecutor(max_workers=2)as pool:checks=list(pool.map(check,sample))
 write(R/'INDEPENDENT1031.json',dict(status='PASS',eye=25,nulls=25,empty=50,checks=checks));clock('stage3_complete',eye_dead=ed,eye_alive=len(eye)-ed,null_dead=nd,null_alive=len(nulls)-nd)
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
