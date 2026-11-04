"""Replay frozen synthetic data only; never open or fit an Eye input.

Default: cached frozen menus, 24 positive plants and their sealed hashes.
--menus: regenerate public-source counts/menus in an owned ignored scope.
--with-nulls: regenerate all16 matched synthetic nulls with the pinned builder.
--solve: replay archived POWER/GATE calls only, in one serial process stream.
No replication here earns fresh owner-gate or additional Eye-run credit.
"""
from fn1004_common import *
MAIN_R=R;MAIN_G=G
import argparse,shutil,urllib.request
import fn1004_common as common
import fn1004_models as models
import fn1004_plants as plants
import fn1004_sourceplant as sourceplant
import fn1004_extract as extract
import fn1004_menus as menus
import fn1004_nulls as nulls
from fn1004_counts import d1
from fn1004_tree import prefix,census
from fn1004_close import parse
from fn1004_physical import replay

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--menus',action='store_true');parser.add_argument('--with-nulls',action='store_true');parser.add_argument('--solve',action='store_true');args=parser.parse_args()
 scope=MAIN_G/('reproduction_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));scope.mkdir();gg=scope/'generated'
 for n in ['books','inputs','outputs','answers','tables','sources','legacy/generated']:(gg/n).mkdir(parents=True,exist_ok=True)
 common.START=datetime.datetime.now(datetime.timezone.utc)
 for mod in list(sys.modules.values()):
  if getattr(mod,'__name__','').startswith('fn1004_'):mod.R=scope;mod.G=gg
 sourceplant.CACHE={};specs=read(MAIN_G/'source_specs.json');pins=read(MAIN_R/'PINS1004.json');f=read(MAIN_R/'FREEZE1004.json');mm=read(MAIN_R/'MENU1004.json')
 for path,h in f['scripts'].items():assert sha(ROOT/path)==h,'Changed frozen component'
 for s in specs:
  original=ROOT/s['path'];dest=gg/'sources'/f'{s["id"]}.txt'
  if original.exists():shutil.copyfile(original,dest)
  else:dest.write_bytes(urllib.request.urlopen(s['url'],timeout=30).read())
  assert sha(dest)==pins['sources'][s['id']]['sha256'],'Changed public source snapshot'
  s['path']=str(dest.relative_to(ROOT))
 write(gg/'source_specs.json',specs);shutil.copyfile(MAIN_R/'CAPS1004.json',scope/'CAPS1004.json')
 if args.menus:
  for source,rep,A in [(a['source'],a['representation'],a['A'])for a in mm['arms']]:
   s=next(s for s in specs if s['id']==source);rows,_=extract.windows(s,A,rep);write(gg/f'windows_{source}_{rep}_{A}.json',rows)
  en=next(s for s in specs if s['id']=='KAL_EN')
  for A in [27,30]:
   rows,_=extract.windows(en,A,'R0');write(gg/'legacy/generated'/f'windows_KAL_EN_R0_{A}.json',rows)
   old,_,_=prefix(rows,1000)
   for e in old:e['source']='KAL_EN'
   write(gg/'legacy/generated'/f'menu_A{A}.json',dict(real=old if A==27 else[]))
  shutil.copyfile(ROOT/'results/marathon72_1002_20261104/PRICE1002.json',gg/'legacy/PRICE1002.json');menus.OLD=gg/'legacy';menus.main()
 else:
  for a in mm['arms']+mm['fallbacks']:
   for name in [f'menu_{a["arm"]}.json',f'reserved_{a["arm"]}.json']:shutil.copyfile(MAIN_G/name,gg/name)
 for a in mm['arms']+mm['fallbacks']:
  assert sha(gg/f'menu_{a["arm"]}.json')==a['menu_sha256'];assert sha(gg/f'reserved_{a["arm"]}.json')==a['reserved_sha256']
 for b in f['source_books']:
  dest=gg/'books'/f'A{b["A"]}_{b["book"]}.txt';old=MAIN_G/'books'/dest.name
  if old.exists():shutil.copyfile(old,dest)
  else:
   raw=gg/'books'/f'pg{b["book"]}.txt';raw.write_bytes(urllib.request.urlopen(b['url'],timeout=30).read());assert sha(raw)==b['raw_sha256'];text=raw.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text);dest.write_text(extract.normalized_map(text[start.end():end.start()],b['A'],b['plant_representation'])[1])
  assert sha(dest)==b['plant_text_sha256'],'Changed public source snapshot'
 def submenu(a,e,seed):
  base=read(gg/f'menu_{a["arm"]}.json');rng=random.Random(seed);real=rng.sample(base['real'],999);hidden=rng.randrange(1000);real.insert(hidden,e);return dict(real=real,D1=d1(real,a['A'],1004100000),D2=rng.sample(base['D2'],100)),hidden
 matched=[]
 for j,a in enumerate(mm['arms']):
  for i,e in enumerate(read(gg/f'reserved_{a["arm"]}.json')):
   seed=1004200000+10000*j+i;m,hidden=submenu(a,e,seed);s=next(s for s in specs if s['id']==a['source']);source=extract.normalized_map((ROOT/s['path']).read_text(),a['A'],'R1')[1];ans,ct=plants.menu_plant(e,source,a['A'],seed,a['model']);ans['hidden']=hidden
   name=f'POWER_{a["arm"]}_{i}';ip=gg/'inputs'/(name+'.json');ap=gg/'answers'/(name+'.json');mp=gg/(f'POWER_menu_{a["arm"]}_{i}.json');write(ip,dict(ct=ct));write(ap,ans);write(mp,m);ref=read(MAIN_R/f'POWER_INPUT_{a["arm"]}_1004.json')['plants'][i];assert sha(ip)==ref['input_sha256']and sha(ap)==ref['answer_sha256']and sha(mp)==ref['menu_sha256'];matched.append(name)
 for j,a in enumerate(f['arms']):
  for i,b in enumerate(x for x in f['source_books']if x['arm']==a['arm']):
   seed=1004300000+10000*j+i;src=sourceplant.packet(f'A{a["A"]}',b['book'],seed);sourceplant.provenance(src);ans,ct=plants.keyed(src['plaintext'],a['A'],seed+10000,a['model']);e=dict(id=f'GATE_TRUE_{a["arm"]}_{i}',kind='real',prefixes=[''.join(ALPH[a['A']][c]for c in row[:n])for row,n in zip(ans['text'],a['shape'])]);m,hidden=submenu(a,e,1004400000+10000*j+i);ans.update(hidden=hidden,source=src,book=b['book']);name=f'GATE_{a["arm"]}_{i}';ip=gg/'inputs'/(name+'.json');ap=gg/'answers'/(name+'.json');mp=gg/f'GATE_menu_{a["arm"]}_{i}.json';write(ip,dict(ct=ct));write(ap,ans);write(mp,m);ref=next(x for x in read(MAIN_R/'GATE_INPUT_SEAL1004.json')['plants']if x['arm']==a['arm']and x['plant']==i);assert sha(ip)==ref['input_sha256']and sha(ap)==ref['answer_sha256']and sha(mp)==ref['menu_sha256'];matched.append(name)
   if args.with_nulls:
    lib=gg/'null1004.dylib'
    if not lib.exists():
     if(MAIN_G/lib.name).exists():shutil.copyfile(MAIN_G/lib.name,lib)
     else:subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(lib)],check=True)
    n,c=nulls.generate(ct,1004500000+10000*j+i,extra_pairs=plants.PAIRS);np=gg/'inputs'/f'GATE_NULL_{a["arm"]}_{i}.json';write(np,dict(ct=n,certificate=c));assert c['label']=='NULL_CERTIFIED'and sha(np)==ref['null_sha256']
 solved=0
 if args.solve:
  for A,src in [(27,'fpm991_engine.cpp'),(30,'a30fn993_engine.cpp')]:
   assert sha(ROOT/'scripts'/src)==pins['files']['scripts/'+src]['sha256'];subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(gg/f'engine{A}')],check=True)
   models.write_table('M61_A4',gg/'tables'/('M61_A4'+('_A27'if A==27 else'')+'.actions'),A)
  for row in (json.loads(x)for x in(MAIN_G/'calls1004.jsonl').read_text().splitlines()):
   if not row['name'].startswith(('POWER_','GATE_')):continue
   common.check_new(row['cap_seconds'],300);ip=MAIN_G/'inputs'/(row['name']+'.in');assert sha(ip)==row['input_sha256'];op=gg/'outputs'/(row['name']+'.jsonl');assert not op.exists();A,ct,crib,domains=parse(ip)
   with ip.open()as fi,op.open('w')as fo:subprocess.run([str(gg/f'engine{A}'),str(gg/'tables'/('M61_A4'+('_A27'if A==27 else'')+'.actions'))],stdin=fi,stdout=fo,check=True,timeout=row['cap_seconds']+30)
   data=[json.loads(x)for x in op.read_text().splitlines()]
   for h in data[:-1]:replay(row['model'],h['w'],h['q'],h['text'],ct,A);assert all(t[:len(c)]==c for t,c in zip(h['text'],crib))
   solved+=1
 write(scope/'REPRODUCTION1004.json',dict(passed=True,positive_plants=len(matched),matched_frozen_input_answer_menu_hashes=True,matched_nulls=16 if args.with_nulls else 0,solver_replays=solved,fresh_owner_gate_credit=False,eye_access=False,scope=str(scope.relative_to(ROOT))));print(canon(read(scope/'REPRODUCTION1004.json')))
if __name__=='__main__':main()
