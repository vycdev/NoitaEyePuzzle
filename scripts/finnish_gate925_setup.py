"""Read-only provenance discovery, exact input copies, and local dependency adaptation."""
import os,sys,json,hashlib,datetime,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/finnish_gate_a30_20261102';G=R/'generated';SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def main():
 pins={};bookfiles=[]
 dirs=['results/small_key_gate_20261102','results/small_key_gate2_20261102','results/small_key_longjob_20261102','results/small_key_longjob2_20261102']
 for d in dirs:
  for p in (ROOT/d).glob('BOOKS*.json'):bookfiles.append(p)
 names=['results/small_key_longjob_20261102/READABILITY_V3.md','results/small_key_gate2_20261102/READABILITY.md','results/small_key_longjob2_20261102/READABILITY_V31_A30.md','results/small_key_longjob2_20261102/DESIGN_V31.md','results/small_key_longjob2_20261102/CAUSES_V31_A30.json','results/small_key_longjob2_20261102/GATE.md','results/small_key_longjob2_20261102/GATE_FREEZE.json','scripts/small_key_gate_longjob.py','results/small_key_solver_20261102/independent898.py','results/small_key_solver_20261102/checker898.py','results/small_key_gate2_20261102/search904.cpp','results/small_key_longjob2_20261102/search918.cpp','results/small_key_longjob2_20261102/engine918.py','results/small_key_longjob2_20261102/native918.py']
 for p in [ROOT/n for n in names]+bookfiles:pins[str(p.relative_to(ROOT))]=sha(p)
 assert pins[names[0]]=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 assert pins[names[2]].startswith('3fdcaab1') and sha(ROOT/names[5]).startswith('73055a07')
 exclusions=set([11940,13920]);books=[]
 for p in bookfiles:
  x=json.loads(p.read_text());books.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
  rows=x if isinstance(x,list) else x.get('rows',[])
  for row in rows:
   if row.get('A')==30 or row.get('language')=='Finnish' or p.name=='BOOKS_A30_V31.json':exclusions.add(row['book'])
  if isinstance(x,dict):
   for ids in x.get('sets',{}).get('30',{}).values():exclusions.update(ids)
 # Copy only known generated inputs. No original file is edited.
 source=SRC/'results/small_key_longjob_20261102/generated/pins/books'
 for bid in [13662,13691,13593,13580,12612,11295,13140,10492,13173]:
  for n in [f'pg{bid}.txt',f'text{bid}.txt',f'seq{bid}.npy']:
   p=source/n;q=G/'books'/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q);pins[str(p)]=sha(p);assert sha(q)==sha(p)
 for n in ['lm30.npy','lex30.json']:
  p=source/n;q=G/'books'/n;shutil.copyfile(p,q);pins[str(p)]=sha(p)
 for n in ['heldout31.jsonl','text13663.txt','seq13663.npy','pg13663.txt','text10863.txt','seq10863.npy','pg10863.txt']:
  p=SRC/'results/small_key_longjob2_20261102/generated'/n;q=G/('old_heldout31.jsonl' if n=='heldout31.jsonl' else 'books/'+n);shutil.copyfile(p,q);pins[str(p)]=sha(p)
 p=SRC/'results/small_key_longjob_20261102/generated/OPENINGS.json';shutil.copyfile(p,G/'OPENINGS.json');pins[str(p)]=sha(p)
 # Adapt only owned copies to shared local common. Their algorithms remain unchanged.
 d=ROOT/'results/small_key_longjob_20261102'
 for name in ['filler','source','readability','salad','adversaries']:
  s=(d/f'{name}917.py').read_text()
  for dep in ['common','filler','source','readability','salad','adversaries']:s=s.replace(f'from {dep}917 import *',f'from finnish_gate925_{dep} import *')
  if name=='source':s=s.replace("G/'source759.dylib'","G/'source759.dylib'")
  if name=='adversaries':s=s.replace("from salad917 import salad","from finnish_gate925_salad import salad")
  (ROOT/f'scripts/finnish_gate925_{name}.py').write_text(s)
 s=(ROOT/'results/small_key_longjob2_20261102/finnish918.py').read_text()
 s=s[:s.index('\ndef install_hbooks')]
 s=s.replace('from common918 import *','from finnish_gate925_readability import *').replace('from source917 import gibbs','from finnish_gate925_source import gibbs').replace('from salad917 import salad','from finnish_gate925_salad import salad').replace('from adversaries917 import structured,validate_plan','from finnish_gate925_adversaries import structured,validate_plan').replace('from filler917 import BOOKCACHE,Book','from finnish_gate925_filler import BOOKCACHE,Book').replace("read(D917/'generated/pins/904/CALIBRATION.json')","read(ROOT/'results/small_key_gate2_20261102/CALIBRATION.json')").replace("D917/f'generated/pins/books/text{bid}.txt'","O/f'text{bid}.txt'")
 (ROOT/'scripts/finnish_gate925_rule.py').write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'results/small_key_gate2_20261102/source759_904.cpp'),'-o',str(G/'source759.dylib')],check=True)
 write(R/'PINS.json',dict(start_utc='2026-11-02T17:57:20Z',files=pins,book_jsons=books,excluded_finnish_books=sorted(exclusions),raw_eye_reads=0,private_reads=0,scope_note='Initial filename-only discovery over results/scripts/notes exceeded exact-path preference; no private/raw/historical-answer content opened. All later reads exact allowlisted paths.',source_clone=str(SRC)))
if __name__=='__main__':main()
