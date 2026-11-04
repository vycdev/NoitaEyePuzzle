import sys;sys.dont_write_bytecode=True
"""Frozen complete opening-menu legality enumeration, never language or fitting."""
from cl1030_census import *
from cl1030_nulls import null
from concurrent.futures import ThreadPoolExecutor
import collections

def freeze():
 assert read(R/'SOUNDNESS1030.json')['status']=='PASS'
 pins=read(R/'PINS1030.json');menu=next(x for x in pins['files']if x['path'].endswith('EYE_MENU_A27.json'))
 write(R/'CENSUS_PROTOCOL1030.json',dict(status='FROZEN_BEFORE_EYE_READ',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),binary=pin(G/'root_engine'),source=pin(ROOT/'scripts/cl1030_roots.cpp'),menu=menu,eye_packet_sha256=pins['eye_packet_sha256_from_committed_metadata'],shape=SHAPE,alphabet=ALPH,keywords=531441,entry_count=1534,null_seeds='1030900000+4*j+i',null_price='first20 j0..19 i0; project 6136 nulls from their wall time plus null construction. If >60 machine minutes, retain one null per entry i0; otherwise four i0..3. Never redraw.',output_schema='entry index, id, kind, surviving keyword count and numeric keyword ids only; no key output',reading_rule='0 survivors=CL_LEGALITY_EMPTY for that crib at151letters; any survivor=OPEN, not evidence',independent='Seed1030920000; 50 dead Eye entries and50 dead nulls, separate992 solver,60s, no language; key or disagreement stops',any_complete='Any root_complete or emitted independent key stops further scientific work and requires Tier2 handling',stage3='Synthetic naming development remains permitted after the census; no fitted Eye search before owner gate',threads=2))
 clock('stage1_protocol_frozen')

def run():
 clock('stage2_eye_census_start')
 f=read(R/'CENSUS_PROTOCOL1030.json');assert sha(G/'root_engine')==f['binary']['sha256'];mp=Path(f['menu']['path']);assert sha(mp)==f['menu']['sha256']
 menu=read(mp);entries=[e for e in menu['real']if e['eligible']]+menu['D1'];assert len(entries)==1534
 pp=L3/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
 if not pp.exists():pp=L1/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
 assert sha(pp)==f['eye_packet_sha256'];raw=pp.read_bytes();(G/'EYE_INPUT1030.json').write_bytes(raw);parent=json.loads(raw)['ciphertext'];assert sum(map(len,parent))==1027
 # Compile before either worker enters the null generator.
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1030_null_kernel.cpp'),str(ROOT/'scripts/cl1030_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
 certlog=G/'EYE_NULL_CERTS1030.jsonl';results=[]
 def work(item):
  j,i=item;e=entries[j];cr=[[ALPH.index(c)for c in s]for s in e['prefixes']];assert list(map(len,cr))==SHAPE
  began=time.monotonic();ct=parent
  if i>=0:
   ct,cert=null(parent,1030900000+4*j+i);write(G/f'null_{j}_{i}.json',dict(ciphertext=ct,certificate=cert))
  x=call(f'census_{j}_{i}',default(ct,cr));s=x['summary']
  assert not s['root_complete'],'COMPLETE_ROOT_STOP'
  row=dict(entry=j,id=e.get('id',str(j)),kind='parent'if i<0 else'null'+str(i),surviving_keyword_count=len(s['survivor_ids']),surviving_keyword_ids=s['survivor_ids'])
  return row,x,time.monotonic()-began
 def consume(items):
  with ThreadPoolExecutor(max_workers=2)as pool:
   for row,x,wall in pool.map(work,items):
    results.append(row)
    with(G/'EYE_CENSUS_JOURNAL1030.jsonl').open('a')as out:out.write(json.dumps(dict(row=row,call=x,total_wall_seconds=wall))+'\n')
    if len(results)%100==0:clock('stage2_progress',entries=len(results))
  return results
 consume([(j,0)for j in range(20)])
 price_rows=[json.loads(v)for v in(G/'EYE_CENSUS_JOURNAL1030.jsonl').read_text().splitlines()];mean=sum(x['total_wall_seconds']for x in price_rows)/20;project=mean*6136/60;count=1 if project>60 else 4
 write(R/'NULL_PRICE1030.json',dict(measured=20,mean_machine_seconds=mean,four_per_entry_projected_machine_minutes=project,nulls_per_entry=count,seeds_frozen=True,pricing_included_in_final_census=True))
 print('NULL_PRICE',project,'nulls per entry',count,flush=True)
 consume([(j,i)for j in range(1534)for i in range(count)if not(i==0 and j<20)])
 clock('stage2_nulls_complete',null_entries=len(results))
 consume([(j,-1)for j in range(1534)])
 rows=sorted(results,key=lambda r:(r['kind'],r['entry']));out=R/'CENSUS_ENTRIES1030.jsonl';out.write_text(''.join(json.dumps(r,separators=(',',':'))+'\n'for r in rows))
 from scipy.stats import fisher_exact
 eye=[r for r in rows if r['kind']=='parent'];nulls=[r for r in rows if r['kind']!='parent'];ed=sum(r['surviving_keyword_count']==0 for r in eye);nd=sum(r['surviving_keyword_count']==0 for r in nulls);fisher=fisher_exact([[ed,len(eye)-ed],[nd,len(nulls)-nd]])
 write(R/'EYE_CENSUS1030.json',dict(status='COMPLETE',eye_dead=ed,eye_alive=len(eye)-ed,null_dead=nd,null_alive=len(nulls)-nd,eye_distribution=dict(collections.Counter(r['surviving_keyword_count']for r in eye)),null_distribution=dict(collections.Counter(r['surviving_keyword_count']for r in nulls)),fisher_report_only=dict(table=[[ed,len(eye)-ed],[nd,len(nulls)-nd]],p=float(fisher.pvalue),odds_ratio=str(fisher.statistic),caveat='Related entries and conditioned nulls; descriptive comparison, not independent population evidence'),full_survivor_list=pin(out),language_calls=0,key_outputs=0,root_complete=0,scope='Frozen1534A27 opening menu underCL at151letters; no family-wide or plaintext exclusion'))
 # Independent solver reads only a seeded subset of already dead cases.
 rng=random.Random(1030920000);sample=rng.sample([r for r in eye if not r['surviving_keyword_count']],50)+rng.sample([r for r in nulls if not r['surviving_keyword_count']],50)
 def check(r):
  j=r['entry'];i=-1 if r['kind']=='parent'else int(r['kind'][4:]);p=historical(G/'inputs'/f'census_{j}_{i}.in');x=independent(f'independent_{j}_{i}',p);s=x['summary'];assert s['status']=='EMPTY'and s['keys']==0 and s['keywords_finished']==531441,('DISAGREEMENT_STOP',r,s);return dict(entry=j,kind=r['kind'],call=x)
 with ThreadPoolExecutor(max_workers=2)as pool:checks=list(pool.map(check,sample))
 write(R/'INDEPENDENT1030.json',dict(status='PASS',eye=50,nulls=50,no_keys=100,all_exhaustive=True,checks=checks))
 clock('stage2_complete',eye_dead=ed,eye_alive=len(eye)-ed,null_dead=nd,null_alive=len(nulls)-nd,independent=100)
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
