"""Pre-pilot D2 amendment after the original R1 source had zero tree tuples."""
from m74_1012_common import *
from m74_1012_tree import prefix
from m74_1012_forms import FAMILIES,d1
import urllib.request

def main():
 clock('stage2_D2_pre_pilot_amendment')
 amendment=dict(reason='BCP paragraph/R1 census empty before menus or pilots; no truth generated, no solver call',sources=[dict(book=29622,section='Gutenberg body, paragraph passages',reps=['R2']),dict(book=10,section='Leviticus and Numbers only, chapter passages',reps=['R1','R2'])],order='source order then representation; first24 distinct canonical tree tuples; no earlier menu read',first_attempt=dict(A=27,total=0,window_sha256=sha(G/'D2_windows_A27.json')))
 write(R/'D2_AMENDMENT1012.json',amendment)
 summary=[];chosen=None
 for bid in [29622,10]:
  path=G/'books'/f'pg{bid}.txt'
  if not path.exists():path.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read())
  raw=path.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);raw=raw[a.end():b.start()]
  if bid==29622:pars=list(enumerate(re.split(r'\n\s*\n',raw)))
  else:
   # Last title occurrences omit the contents list. Exact KJV printed headings.
   start=raw.rfind('The Third Book of Moses: Called Leviticus');end=raw.find('The Fifth Book of Moses: Called Deuteronomy',start)
   assert 0<=start<end
   body=raw[start:end];pars=list(enumerate(re.split(r'(?m)(?=^\d+:1\s)',body)))
  for rep in (['R2']if bid==29622 else['R1','R2']):
   allrows={};allentries={};totals=[]
   for A in [27,30]:
    rows=[]
    for sec,par in pars:
     for pos in [0]+[m.end()for m in re.finditer(r'[.!?][\s"”’\)\]]+',par)]:
      s=unicodedata.normalize('NFC',par[pos:].lower());s=re.sub(r'\s+',' ',s)if rep=='R1'else s
      s=''.join(c for c in s if c in(ALPH[A]if rep=='R1'else ALPH[A].strip())).strip()
      if len(s)>=3:rows.append(dict(line=len(rows)+1,runo=sec,text=s[:max(L)+1]))
    es,counts,visits=prefix(rows,24);allrows[A]=rows;allentries[A]=es;totals.append(dict(A=A,book=bid,rep=rep,entries=len(es),counts=counts,visits=visits))
   summary+=totals
   if all(len(es)==24 for es in allentries.values()):chosen=(bid,rep,allrows,allentries);break
  if chosen:break
 assert chosen,('D2_NO_COMPLETE_SOURCE',summary)
 bid,rep,rows,entries=chosen;menus=[]
 for A in [27,30]:
  write(G/f'D2_chosen_windows_A{A}.json',rows[A]);write(G/f'D2_A{A}.json',entries[A])
  for j,f in enumerate(FAMILIES):
   real=read(G/f'forms_{f["id"]}_A{A}.json');decoys=entries[A][3*j:3*j+3]
   for i,e in enumerate(decoys):e.update(id=f'D2_A{A}_{3*j+i:03}',kind='D2',source=f'PG{bid}',representation=rep)
   m=dict(real=real,D1=d1(real,A),D2=decoys);write(G/f'menu_{f["id"]}_A{A}.json',m)
   menus.append(dict(A=A,family=f['id'],real=24,D1=24,D2=3,sha256=sha(G/f'menu_{f["id"]}_A{A}.json'),all_tree_pass=True))
 write(R/'MENU_FREEZE1012.json',dict(menus=menus,D2_censuses=summary,D2_chosen=[bid,rep],D2_raw_sha256=sha(G/'books'/f'pg{bid}.txt'),proposals_sha256=sha(R/'PROPOSALS1012.json'),D2_rule_sha256=sha(R/'D2_SOURCE_RULE1012.json'),D2_amendment_sha256=sha(R/'D2_AMENDMENT1012.json'),freeze_before_pilot=True,scope='192real/192D1/24D2 per alphabet;8families×51calls'))
 clock('stage2_all_menus_ready',D2_chosen=[bid,rep])
if __name__=='__main__':main()
