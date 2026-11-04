"""Regenerate historical synthetic inputs/calls in a fresh owned directory.

Historical seeds and books: replication only, never a fresh owner gate and never
an Eye run. Public snapshots must match their frozen hashes. No old output is
modified. Run from the pinned final commit.
"""
import os,sys,datetime,json,shutil,urllib.request,importlib.util,argparse
from pathlib import Path
sys.dont_write_bytecode=True
import m72_1002_common as c

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--prepare-only',action='store_true');args=parser.parse_args();original=c.R;origG=c.G;start=datetime.datetime.now(datetime.timezone.utc);target=origG/('reproduction_'+start.strftime('%Y%m%dT%H%M%SZ'));target.mkdir(exist_ok=False)
 c.R=target;c.G=target/'generated';c.START=start
 for d in ['tmp','cache','books','tables','inputs','outputs','answers']:(c.G/d).mkdir(parents=True,exist_ok=True)
 for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(c.G/'tmp')
 os.environ.update(XDG_CACHE_HOME=str(c.G/'cache'),CLANG_MODULE_CACHE_PATH=str(c.G/'cache/clang'))
 def fetch(dest,url,expected,old=None):
  dest.parent.mkdir(parents=True,exist_ok=True)
  if old and Path(old).is_file():dest.write_bytes(Path(old).read_bytes())
  else:dest.write_bytes(urllib.request.urlopen(url,timeout=60).read())
  assert c.sha(dest)==expected,('Frozen public snapshot changed',url)
  return dest
 proposal=c.read(original/'PROPOSALS1002.json');newton_ready=False
 for s in proposal['sources']:
  old=c.ROOT/s['path'];dest=c.G/'books'/old.name
  if s['id'].startswith('NEWTON')and not old.exists():
   base=c.G/'newton_snapshot';folder=base/'data/reference_texts';folder.mkdir(parents=True,exist_ok=True);m=c.read(c.ROOT/'data/reference_texts/newton_ms28_manifest.json')
   if not newton_ready:
    fetch(folder/'newton_ms28_source.html',m['source']['url'],m['source']['sha256'])
    spec=importlib.util.spec_from_file_location('m72_newton_reference',c.ROOT/'scripts/prepare_newton_ms28_reference_texts.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);mod.ROOT=base;mod.main();newton_ready=True
   old=folder/old.name
  fetch(dest,s['url'],s['sha256'],old);s['path']=str(dest.relative_to(c.ROOT))
 c.write(c.R/'PROPOSALS1002.json',proposal)
 for name in ['RULES1002.md','PROPOSALS_PUSHED1002.json','FREEZE1002.json','GATE_PUSHED1002.json','FRESHNESS1002.json']:
  shutil.copyfile(original/name,c.R/name)
 pins=c.read(original/'PINS1002.json');pins['source_files']={s['path']:dict(sha256=s['sha256'],bytes=s['bytes'])for s in proposal['sources']};c.write(c.R/'PINS1002.json',pins)
 from m72_1002_models import write_table
 for A,src in [(27,'fpm991_engine.cpp'),(30,'a30fn993_engine.cpp')]:
  c.subprocess.run(['clang++','-O3','-std=c++17',str(c.ROOT/'scripts'/src),'-o',str(c.G/f'engine{A}')],check=True)
  for model in ['M61_A4','M61_A1']:write_table(model,c.G/'tables'/(model+(''if A==30 else'_A27')+'.actions'),A)
 c.subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(c.ROOT/'scripts/lfn981_null_kernel.cpp'),str(c.ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(c.G/'null1002.dylib')],check=True)
 c.write(c.R/'BUILD1002.json',dict(files={str(p.relative_to(c.ROOT)):c.sha(p)for p in list((c.G/'tables').glob('*.actions'))+[c.G/'engine27',c.G/'engine30',c.G/'null1002.dylib']}))
 from m72_1002_tree import windows,kalevala_segments,prefix
 en=next(s for s in proposal['sources']if s['id']=='KAL_EN');rows,_=windows(kalevala_segments(c.ROOT/en['path'],'en'),27);es,_,_=prefix(rows,1000);c.write(c.G/'reproduced1000_menu.json',dict(real=es,decoy=[]));assert c.sha(c.G/'reproduced1000_menu.json')==c.read(original/'REPLAY1002.json')['menu_sha256']
 import m72_1002_counts as count
 sys.argv=[sys.argv[0],'--census-only'];count.main()
 import m72_1002_menus as menu
 menu.main()
 for arm in c.read(original/'MENU1002.json')['arms']:assert c.sha(c.G/f'menu_A{arm["A"]}.json')==arm['menu_sha256']
 fresh=c.read(original/'FRESHNESS1002.json')
 for b in fresh['chosen']:
  dest=c.G/'books'/f'pg{b["book"]}.txt';fetch(dest,b['url'],b['raw_sha256'],origG/'books'/dest.name);raw=dest.read_text(encoding='utf-8-sig');startmark=c.re.search(r'\*\*\* START OF .*?\*\*\*',raw);endmark=c.re.search(r'\*\*\* END OF .*?\*\*\*',raw);text=''.join(ch for ch in c.unicodedata.normalize('NFC',raw[startmark.end():endmark.start()].lower())if ch in c.ALPH[b['A']]);text=text if b['plant_representation']=='R0'else text.replace(' ','');p=c.G/'books'/f'A{b["A"]}_{b["book"]}.txt';p.write_text(text);assert c.sha(p)==b['plant_text_sha256']
 c.write(c.R/'REPRODUCTION_ONLY.json',dict(historical_seeds=True,new_owner_gate_credit=False,eye_calls=0,source_hashes_and_menus_reproduced=True,output=str(c.R)))
 if not args.prepare_only:
  import m72_1002_campaign as campaign
  campaign.power();campaign.gate_generate();campaign.gate()
 print('Historical synthetic replication only; no Eye calls; no new owner-gate credit. Output:',c.R,flush=True)
if __name__=='__main__':main()
