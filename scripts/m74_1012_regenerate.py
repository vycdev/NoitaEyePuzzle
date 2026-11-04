"""Rebuild all frozen menus and32 synthetic plants in a new ignored scope.

No solver, gate, Eye packet, historical Eye answer, forbidden concurrent output
or external post is used. Cached public raw books are authenticated; missing
public books may be downloaded without login. Rebuilt controls earn no gate credit.
"""
import os,sys
os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.dont_write_bytecode=True
from m74_1012_common import *
import m74_1012_common as common
import m74_1012_forms as forms
import m74_1012_d2_bard as bard
from m74_1012_plants import menu_plant
import shutil,urllib.request

def main():
 original_R=R;original_G=G;scope=G/('regeneration_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));gg=scope/'generated'
 for d in ['books','inputs','answers','tmp','cache']:(gg/d).mkdir(parents=True,exist_ok=True)
 for mod in [common,forms,bard]:mod.R=scope;mod.G=gg
 for n in ['TMPDIR','TMP','TEMP']:os.environ[n]=str(gg/'tmp')
 for name in ['PRIOR_FORMS1012.md','SKELETON1012.md','PROPOSALS1012.json']:
  shutil.copyfile(original_R/name,scope/name)
 raw=gg/'books/pg100.txt';cached=original_G/'books/pg100.txt'
 if cached.exists():shutil.copyfile(cached,raw)
 else:raw.write_bytes(urllib.request.urlopen('https://www.gutenberg.org/cache/epub/100/pg100.txt',timeout=60).read())
 frozen=read(original_R/'MENU_FREEZE1012.json');assert sha(raw)==frozen['D2_raw_sha256']
 forms.main();bard.main()
 for m in frozen['menus']:assert sha(gg/f'menu_{m["family"]}_A{m["A"]}.json')==m['sha256']
 books=read(original_R/'POWER_BOOKS1012.json')['books'];sources={}
 for b in books:
  p=ROOT/b['path']
  if p.exists():text=p.read_text()
  else:
   rp=gg/'books'/f'pg{b["book"]}.txt';rp.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{b["book"]}/pg{b["book"]}.txt',timeout=60).read());assert sha(rp)==b['raw_sha256'];rawtext=rp.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',rawtext);z=re.search(r'\*\*\* END OF .*?\*\*\*',rawtext);text=unicodedata.normalize('NFC',rawtext[a.end():z.start()].lower());text=re.sub(r'\s+',' ',text);text=''.join(c for c in text if c in ALPH[b['A']]).strip()
  assert hashlib.sha256(text.encode()).hexdigest()==b['normalized_sha256'];sources[b['book']]=text
 matched=[]
 for A in [27,30]:
  for j,f in enumerate(forms.FAMILIES):
   menu=read(gg/f'menu_{f["id"]}_A{A}.json');seal=read(original_R/f'POWER_INPUT_SEAL_{f["id"]}_A{A}_1012.json')
   for i,rank in enumerate([0,23]):
    b=[b for b in books if b['A']==A][i];seed=1012200000+A*10000+j*100+i;ans,ct=menu_plant(menu['real'][rank],sources[b['book']],A,seed);ans.update(book=b['book'],truth_entry=menu['real'][rank]['id']);name=f'POWER_A{A}_{f["id"]}_p{i}'
    ip=gg/'inputs'/(name+'.json');ap=gg/'answers'/(name+'.json');write(ip,dict(ct=ct));write(ap,ans);ref=next(c for c in seal['plants']if c['name']==name)
    assert sha(ip)==ref['input_sha256']and sha(ap)==ref['answer_sha256'];matched.append(name)
 write(scope/'REGENERATION1012.json',dict(passed=True,menus=16,synthetic_packets=len(matched),all_frozen_input_answer_menu_hashes_match=True,solver_calls=0,eye_access=False,fresh_gate_credit=False))
 write(original_R/'REGENERATION1012.json',dict(passed=True,scope=str(scope.relative_to(ROOT)),receipt_sha256=sha(scope/'REGENERATION1012.json'),menus=16,plants=32,solver_calls=0,eye_access=False))
 print(canon(read(scope/'REGENERATION1012.json')))
if __name__=='__main__':main()
