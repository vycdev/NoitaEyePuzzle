"""Public dictionary/source preparation. No Eye input."""
import sys,json,re,hashlib,unicodedata,csv,io,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/dictionary_key_sweep_20261023';GEN=OUT/'generated'
sys.path.insert(0,str(GEN/'deps'))
from wordfreq import iter_wordlist,top_n_list
from historical_wak_source import read_index
AZ='ABCDEFGHIJKLMNOPQRSTUVWXYZ';FI=AZ+'ÅÄÖ';inputs=[];sources={}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 p=Path(p);b=p.read_bytes();inputs.append(dict(path=str(p),bytes=len(b),sha256=sha(b)));return b
def download(name,url):
 p=GEN/name
 if not p.exists():
  with urllib.request.urlopen(url,timeout=90) as r:b=r.read()
  p.write_bytes(b)
 b=read(p);inputs[-1]['url']=url;return b
def words(text):return re.findall(r'[A-Za-zÅÄÖåäö]+',unicodedata.normalize('NFC',text))
def norm(s):return unicodedata.normalize('NFC',s).upper()
def keep(items):return sorted({norm(x) for x in items if x and set(norm(x))<=set(FI)})
def add(name,items):
 items=keep(items);p=GEN/(name+'.txt');p.write_text('\n'.join(items)+'\n',encoding='utf8');sources[name]=dict(count=len(items),path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p.read_bytes()));return items
def main():
 en=download('dwyl_english.txt','https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt').decode('utf8')
 kotus=download('kotus.xml','https://www.grammaticalframework.org/lib/src/finnish/kotus/src/kotus-sanalista_v1.xml')
 add('english_dwyl',en.splitlines());add('finnish_kotus',[x.text for x in ET.fromstring(kotus).iter('s')])
 for lang in ('en','fi'):
  add('wordfreq_'+lang,list(iter_wordlist(lang)))
  frequent=[]
  for s in iter_wordlist(lang):
   s=norm(s)
   if s and set(s)<=set(FI) and s not in frequent:frequent.append(s)
   if len(frequent)==5000:break
  (GEN/('frequent_'+lang+'.json')).write_text(json.dumps(frequent,ensure_ascii=True),encoding='utf8')
 # Exact content allowlist; index listing allowed, source execution forbidden.
 paths=[ROOT/'results/historical_runtime_translations_20261016/generated/payload-2326595580679356504-retry3/data/translations/common_new.csv',Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/translations/common.csv'),Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/translations/common_new.csv')]
 trains={'en':[],'fi':[]}
 for i,p in enumerate(paths):
  if not p.exists():continue
  text=read(p).decode('utf-8-sig');add('game_translation_'+str(i),words(text))
  rows=list(csv.reader(io.StringIO(text)));header=rows[0]
  for lang in trains:
   cols=[j for j,x in enumerate(header) if x.strip().lower() in (lang,{'en':'english','fi':'finnish'}[lang])]
   for row in rows[1:]:
    for j in cols:
     if j<len(row):trains[lang].append(row[j])
 for label,p,count in [('october',ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak',12144),('current',Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/data.wak'),None)]:
  selected=['data/scripts/gun/gun_actions.lua','data/materials.xml','data/biome/_biomes_all.xml']
  with p.open('rb') as f:
   if count is None:
    import struct
    h=f.read(16);count=struct.unpack('<4I',h)[1];f.seek(0)
   _,idx=read_index(f,p.stat().st_size,count);text=[]
   for member in selected:
    e=idx[member];f.seek(e['offset']);b=f.read(e['bytes']);inputs.append(dict(archive=str(p),member=member,bytes=len(b),sha256=sha(b)));text.append(b.decode('utf-8-sig'))
   # Translations may be WAK members rather than loose files.
   for member in ('data/translations/common.csv','data/translations/common_new.csv'):
    if member not in idx:continue
    e=idx[member];f.seek(e['offset']);b=f.read(e['bytes']);inputs.append(dict(archive=str(p),member=member,bytes=len(b),sha256=sha(b)));text.append(b.decode('utf-8-sig'))
   add('game_'+label,words('\n'.join(text)))
 for lang,rel in [('en','data/reference_texts/kalevala_english_pg5186.txt'),('fi','data/reference_texts/kalevala_finnish_pg7000.txt')]:
  text=read(ROOT/rel).decode('utf-8-sig');add('kalevala_'+lang,words(text));trains[lang].append(text)
  (GEN/('training_'+lang+'.txt')).write_text('\n'.join(trains[lang]),encoding='utf8')
 union=set()
 for s in sources.values():union.update((ROOT/s['path']).read_text('utf8').splitlines())
 add('keys',union)
 import importlib.metadata
 manifest=dict(inputs=inputs,sources=sources,wordfreq_version=importlib.metadata.version('wordfreq'),normalization='NFC uppercase; keep whole alphabetic tokens A..Z/ÅÄÖ; no accent folding or silent deletion inside tokens. Source texts split on all nonletters for token keys; unspaced keys only. Wordfreq lists include observed common inflections; no claim of all possible Finnish inflections.',pair_menu='Ordered Cartesian product of first5000 alphabetic wordfreq entries per language, joined without separator; only if measured throughput allows. Lists preserve frequency order.',Eye_reads=0)
 (OUT/'WORD_SOURCES.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v['count'] for k,v in sources.items()}),flush=True)
if __name__=='__main__':main()
