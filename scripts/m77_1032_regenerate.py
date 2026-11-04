"""Regenerate the frozen pilot input packets into a fresh owned directory.

This seed replay performs source construction and null generation only. It does
not search for plaintext, regrade a gate, read Eye payloads, or add power cases.
"""
from pathlib import Path
import argparse,shutil,os,subprocess,json,hashlib,urllib.request,re,unicodedata
import m77_1032_common as c
parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
output=Path(args.output).resolve();original_r=c.R;original_g=c.G
assert output.is_relative_to(original_g)and not output.exists(),'Choose a fresh destination under this task generated directory'
c.R=output/'receipts';c.G=output/'generated';c.R.mkdir(parents=True)
for d in ['tmp','cache','inputs','outputs','answers','books','models']:(c.G/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(c.G/'tmp'),TMP=str(c.G/'tmp'),TEMP=str(c.G/'tmp'),XDG_CACHE_HOME=str(c.G/'cache'),CLANG_MODULE_CACHE_PATH=str(c.G/'cache/clang'))
for name in ['PILOT_FREEZE1032.json','PILOT_PUSHED1032.json']:shutil.copy2(original_r/name,c.R/name)
f=c.read(c.R/'PILOT_FREEZE1032.json')
for b in f['books']:
 a=b['A'];name=f'A{a}_{b["book"]}.txt';available=original_g/'books'/name
 if available.exists():shutil.copy2(available,c.G/'books'/name)
 else:
  raw=urllib.request.urlopen(b['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==b['raw_sha256']
  text=raw.decode('utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert start and end
  text=''.join(ch for ch in unicodedata.normalize('NFC',text[start.end():end.start()].lower())if ch in c.ALPH[a]);(c.G/'books'/name).write_text(text)
 assert c.sha(c.G/'books'/name)==b['normalized_sha256']
import m77_1032_models as models
import m77_1032_source as source
import m77_1032_pilot as pilot
for model in models.MODELS:
 for a in [27,30]:models.table(model,83,a)
for name,compiler in [('source',['clang++','-O3','-std=c++17',str(c.ROOT/'scripts/m77_1032_source.cpp')]),('null1032.dylib',['clang++','-O3','-std=c++17','-dynamiclib',str(c.ROOT/'scripts/m76_1025_null.cpp'),str(c.ROOT/'scripts/a27_eye947_detect759.cpp')])]:
 if(original_g/name).exists():shutil.copy2(original_g/name,c.G/name)
 else:subprocess.run(compiler+['-o',str(c.G/name)],check=True)
pilot.generate()
old=c.read(original_r/'PILOT_INPUT_SEAL1032.json');new=c.read(c.R/'PILOT_INPUT_SEAL1032.json');checks=[]
for before,after in zip(old['jobs'],new['jobs']):
 assert before['name']==after['name'];p=c.read(before['path']);q=c.read(after['path']);assert p==q
 a=c.read(before['answer']);b=c.read(after['answer'])
 for key in ['model','A','text','w','q','source','original_text','required_structure','checks']:assert a[key]==b[key],(before['name'],key)
 checks.append(before['name'])
result=dict(status='PASS',packets=len(checks),source_calls=8,null_replays=8,packet_names=checks,scope='Same eight cases/keys/seeds, input regeneration only; no additional decoder or owner-power study.',output=str(output));c.write(original_r/'REGENERATION1032.json',result);print(json.dumps(result),flush=True)
