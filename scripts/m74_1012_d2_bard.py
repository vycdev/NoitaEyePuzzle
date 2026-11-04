"""Final pre-pilot natural D2 extension: Shakespeare scene-bounded verse starts."""
from m74_1012_common import *
from m74_1012_tree import prefix,all_count
from m74_1012_forms import FAMILIES,d1
import urllib.request

def main():
 clock('stage2_D2_bard_amendment')
 write(R/'D2_BARD_RULE1012.json',dict(reason='Earlier BCP/R1,R2 and Leviticus/Numbers R1,R2 have zero complete tree tuples before any pilot; original generation receipts preserved',book=100,url='https://www.gutenberg.org/cache/epub/100/pg100.txt',role='natural D2 only both alphabets',passages='split Gutenberg body at printed ACT/SCENE or uppercase play headings; line starts inside a passage, including dialogue and speaker labels',representation_order=['R1','R2'],choice='first representation with at least24 distinct tree tuples, canonical tier/position order',normalizers='pinned1002 R1/R2',earlier_menus_accessed=False))
 p=G/'books/pg100.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen('https://www.gutenberg.org/cache/epub/100/pg100.txt',timeout=60).read())
 raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);raw=raw[a.end():b.start()]
 pars=re.split(r'(?m)^\s*(?:ACT [IVXLC]+\.?|SCENE [IVXLC0-9]+[^\n]*|[A-Z][A-Z ,’\x27-]{15,})\s*$',raw)
 summary=[];chosen=None
 for rep in ['R1','R2']:
  entries={};rowsall={}
  for A in [27,30]:
   rows=[]
   for sec,par in enumerate(pars):
    text='';starts=[]
    for line in par.splitlines(keepends=True):
     # Build normalised line chunks; R1 collapses whitespace across a line seam.
     s=unicodedata.normalize('NFC',line.lower());s=re.sub(r'\s+',' ',s)if rep=='R1'else s
     s=''.join(c for c in s if c in(ALPH[A]if rep=='R1'else ALPH[A].strip()))
     if rep=='R1'and text.endswith(' ')and s.startswith(' '):s=s[1:]
     lead=len(s)-len(s.lstrip(' '));starts.append(len(text)+lead);text+=s
    seen=set()
    for off in starts:
     if off in seen:continue
     seen.add(off)
     if len(text)-off>=3:rows.append(dict(line=len(rows)+1,runo=sec,text=text[off:off+max(L)+1]))
   es,counts,visited=prefix(rows,24);entries[A]=es;rowsall[A]=rows;summary.append(dict(A=A,rep=rep,rows=len(rows),counts=counts,entries=len(es),visits=visited))
  if all(len(es)==24 for es in entries.values()):chosen=(rep,entries,rowsall);break
 assert chosen,('D2_BARD_TREE_EMPTY',summary)
 rep,es,rows=chosen;menus=[]
 for A in [27,30]:
  write(G/f'D2_chosen_windows_A{A}.json',rows[A]);write(G/f'D2_A{A}.json',es[A])
  for j,f in enumerate(FAMILIES):
   real=read(G/f'forms_{f["id"]}_A{A}.json');ds=es[A][3*j:3*j+3]
   for i,e in enumerate(ds):e.update(id=f'D2_A{A}_{3*j+i:03}',kind='D2',source='PG100',representation=rep)
   m=dict(real=real,D1=d1(real,A),D2=ds);write(G/f'menu_{f["id"]}_A{A}.json',m)
   menus.append(dict(A=A,family=f['id'],real=24,D1=24,D2=3,sha256=sha(G/f'menu_{f["id"]}_A{A}.json'),all_tree_pass=True))
 write(R/'MENU_FREEZE1012.json',dict(menus=menus,D2_censuses=summary,D2_chosen=[100,rep],D2_raw_sha256=sha(p),proposals_sha256=sha(R/'PROPOSALS1012.json'),D2_rule_sha256=sha(R/'D2_BARD_RULE1012.json'),freeze_before_pilot=True,scope='192real/192D1/24D2 per alphabet;8families×51calls'))
 clock('stage2_all_menus_ready',D2_chosen=[100,rep])
if __name__=='__main__':main()
