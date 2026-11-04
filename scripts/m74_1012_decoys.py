"""Frozen natural D2-source law; never imports or opens an old crib menu."""
from m74_1012_common import *
from m74_1012_tree import prefix,all_count
from m74_1012_forms import d1,FAMILIES
import urllib.request

def norm(raw,A):
 raw=unicodedata.normalize('NFC',raw.lower());raw=re.sub(r'\s+',' ',raw)
 return ''.join(c for c in raw if c in ALPH[A]).strip()
def main():
 clock('stage2_decoy_before')
 # Recipe is recorded before fetching/counting. D2 is a natural source control,
 # not a claimed language-matched Finnish passage.
 spec=dict(id='BCP_SCOTTISH',book=29622,url='https://www.gutenberg.org/cache/epub/29622/pg29622.txt',role='D2 only both alphabets',representation='1002 R1: whitespace collapse then alphabet filter',passage='one nonempty paragraph inside Gutenberg START/END; sentence starts inside it; never crosses paragraph',order='pinned tree tier then source position, first24 distinct; three per family in family order',selection='fixed before source download and counter run')
 write(R/'D2_SOURCE_RULE1012.json',spec)
 path=G/'books/pg29622.txt'
 if not path.exists():path.write_bytes(urllib.request.urlopen(spec['url'],timeout=40).read())
 raw=path.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);raw=raw[start.end():end.start()]
 out=[]
 for A in [27,30]:
  rows=[]
  for sec,par in enumerate(re.split(r'\n\s*\n',raw)):
   for match in [0]+[m.end()for m in re.finditer(r'[.!?][\s"”’\)\]]+',par)]:
    s=norm(par[match:],A)
    if len(s)>=3:rows.append(dict(line=len(rows)+1,runo=sec,text=s[:max(L)+1]))
  write(G/f'D2_windows_A{A}.json',rows)
  es,counts,visits=prefix(rows,24)
  assert len(es)==24,('D2_NATURAL_SOURCE_SHORTAGE',A,len(es),counts)
  for j,f in enumerate(FAMILIES):
   real=read(G/f'forms_{f["id"]}_A{A}.json');decoys=es[3*j:3*j+3]
   for i,e in enumerate(decoys):e.update(id=f'D2_A{A}_{3*j+i:03}',kind='D2',source='PG29622',representation='R1')
   m=dict(real=real,D1=d1(real,A),D2=decoys);write(G/f'menu_{f["id"]}_A{A}.json',m)
   out.append(dict(A=A,family=f['id'],real=24,D1=24,D2=3,sha256=sha(G/f'menu_{f["id"]}_A{A}.json'),all_tree_pass=True))
  write(G/f'D2_A{A}.json',es)
  out.append(dict(A=A,D2_source_counts=counts,D2_windows=len(rows),visits=visits,window_sha256=sha(G/f'D2_windows_A{A}.json')))
 write(R/'MENU_FREEZE1012.json',dict(menus=out,proposals_sha256=sha(R/'PROPOSALS1012.json'),D2_rule_sha256=sha(R/'D2_SOURCE_RULE1012.json'),D2_raw_sha256=sha(path),freeze_before_pilot=True,scope='192real/192D1/24D2 per alphabet; 8 families×51calls'))
 clock('stage2_all_menus_ready')
if __name__=='__main__':main()
