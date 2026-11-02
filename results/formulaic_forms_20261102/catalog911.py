"""Deterministic public records; no observers are imported or called."""
from runtime911 import *
from source901 import normalize
import re
from bs4 import BeautifulSoup

def line_records(lines,lang,select):
 out=[]
 for i,line in enumerate(lines):
  if not select(i,line):continue
  text=normalize(re.sub(r'^\s*\d+[.]\s*','',line),lang)
  if text:out.append(dict(text=text,line_start=i+1,line_end=i+1))
 return out
def paragraphs(lines,lang,start=0,end=None):
 out=[];i=start;end=len(lines)if end is None else end
 while i<end:
  if not lines[i].strip():i+=1;continue
  j=i+1
  while j<end and lines[j].strip():j+=1
  raw=' '.join(lines[i:j]);text=normalize(raw,lang)
  # Metadata-only headings, illustration and editorial footnote blocks.
  if len(text)>15 and not raw.strip().isupper()and not raw.lstrip().startswith(('[Illustration','[Sidenote','[Footnote'))and not re.match(r'^\s{5,}\[',raw):
   out.append(dict(text=text,line_start=i+1,line_end=j))
  i=j
 return out
def point(lines,pattern,minimum=0,last=False):
 found=[i for i,l in enumerate(lines)if i>=minimum and re.search(pattern,l)]
 assert found,pattern
 return found[-1]if last else found[0]
def load_source(q):
 path=ROOT/q['path'];assert sha(path)==q['sha256']
 if path.suffix=='.html':
  soup=BeautifulSoup(path.read_bytes(),'html.parser');root=soup.select_one('.mw-parser-output')
  for e in root.select('.ws-noexport,style,script,.pagenum,.mw-editsection'):e.decompose()
  lines=root.get_text('\n',strip=True).splitlines()
  return lines
 lines=path.read_text(encoding='utf-8-sig').splitlines()
 # Preserve absolute original line numbers; discard Gutenberg end matter.
 end=next(i for i,l in enumerate(lines)if l.startswith('*** END OF'))
 return lines[:end]
def extract(q):
 lines=load_source(q);ident=q['id'];lang=q['language'];genre=q['genre'];out=[];method=''
 def doc(rs,suffix='',**kw):
  assert rs,(ident,suffix)
  return dict(id=ident+suffix,source_id=ident,name=q['title']+suffix,genre=genre,lang=lang,half=q['half'],records=rs,**kw)
 if ident=='pg25954' or 'Most_Holy_Name'in ident:return []
 if ident.startswith('litany_'):
  rs=line_records(lines,lang,lambda i,l:bool(l.strip()));return [doc(rs,method='complete HTML invocation lines; no expansion of responses')]
 if genre=='cumulative_tales':
  names=[('THE OLD WOMAN AND HER PIG','HOW JACK WENT TO SEEK HIS FORTUNE'),('TITTY MOUSE AND TATTY MOUSE','JACK AND HIS GOLDEN SNUFF-BOX'),('HENNY-PENNY','CHILDE ROWLAND'),('THE CAT AND THE MOUSE','THE FISH AND THE RING')]if ident=='pg7439'else[('The Wee Bannock','Johnny Gloke')]
  for a,b in names:
   start=point(lines,'^'+re.escape(a)+r'[.]?$',minimum=300)+1;end=point(lines,'^'+re.escape(b)+r'[.]?$',minimum=start)
   rs=paragraphs(lines,lang,start,end);out.append(doc(rs,'|'+a,method='whole named tale; original paragraphs',start_line=start+1,end_line=end))
  return out
 if genre=='ship_logs':
  pattern=r'^(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),?\s+(?:[A-Z][a-z]+\s+)?\d'
  starts=[i for i,l in enumerate(lines)if re.search(pattern,l)]
  if len(starts)>=9:
   rs=[]
   for a,b in zip(starts,starts[1:]+[len(lines)]):
    text=normalize(' '.join(l for l in lines[a:b]if not l.startswith(('CHAPTER','['))),lang)
    if text:rs.append(dict(text=text,line_start=a+1,line_end=b))
   return[doc(rs,method='weekday-date daily entries',detected_dates=len(starts))]
  start=point(lines,r'^CHAPTER I[.]?$',minimum=300)
  return[doc(paragraphs(lines,lang,start),method='predeclared paragraph fallback',detected_dates=len(starts))]
 if genre=='expedition':
  start=point(lines,r'^CHAPTER I[.]?$',minimum=500 if ident=='pg11579'else 200)
  return[doc(paragraphs(lines,lang,start),method='original blank-line paragraphs',start_line=start+1)]
 if genre=='diaries':
  start=point(lines,r'^JANUARY 1659-1660$')if ident=='pg4200'else point(lines,r'^I was born at Wotton')
  end=next((i for i in range(start+1,len(lines))if lines[i].startswith('APPENDIX')),len(lines))
  return[doc(paragraphs(lines,lang,start,end),method='original diary paragraphs',start_line=start+1,end_line=end)]
 if genre=='litanies':
  start=point(lines,r'^\s*The Litany Of The Saints[.]$')+1
  end=point(lines,r'^\s*Let Us Pray[.]?\s*$',minimum=start)+1
  # Include all invocations before the final collect, retaining response lines.
  rs=line_records(lines,lang,lambda i,l:start<=i<end and bool(l.strip())and not re.match(r'^\s*\{\d+\}',l))
  return[doc(rs,'|SAINTS',method='complete invocation series through Let Us Pray',start_line=start+1,end_line=end)]
 if genre=='refrain_ballads':
  start=point(lines,r'^Chevy Chace$'if ident=='pg9405'else r'^THE HUNTING OF THE CHEVIOT$',minimum=300,last=False)
  rs=line_records(lines,lang,lambda i,l:i>start and bool(re.match(r'^ {5,}\S'if ident=='pg9405'else r'^ {2,}\S',l))and not l.strip().isupper()and not re.match(r'^\s*\d+[.]?\s*$',l))
  return[doc(rs,method='indented printed verse lines; unindented prose notes removed',start_line=start+1)]
 if ident=='pg7000':
  start=point(lines,r'^\s*Mieleni minun tekevi,')
  rs=line_records(lines,lang,lambda i,l:i>=start and l.startswith('  ')and not re.search(r'\bruno\s*$',l,re.I)and not l.strip().isupper())
 elif ident=='pg48380':
  start=point(lines,r'^\s*Mieleni minun tekewi,')
  rs=line_records(lines,lang,lambda i,l:i>=start and bool(re.match(r'^ {5,}(?:\d+[.]\s*)?\S',l))and not l.strip().isupper())
 elif ident=='pg5186':
  start=point(lines,r'^In primeval times, a maiden,')
  rs=line_records(lines,lang,lambda i,l:i>=start and bool(l.strip())and not l.strip().isupper()and not l.startswith('RUNE '))
 elif ident in ('pg25953','pg33089'):
  start=point(lines,r'^RUNO I[.]?--'if ident=='pg25953'else r'^RUNO XXVI[.]?--')
  end=point(lines,r'^NOTES' ,minimum=start)if any(l.startswith('NOTES')for l in lines[start:])else len(lines)
  rs=line_records(lines,lang,lambda i,l:start<=i<end and bool(re.match(r'^ {2,}\S',l))and not l.strip().isupper()and not re.match(r'^\s*\d+\s*$',l))
 elif ident=='pg7078':
  start=point(lines,r'^\s*Ne varsin valehtelevat,')
  rs=line_records(lines,lang,lambda i,l:i>=start and bool(re.match(r'^ {8,}\S',l))and not re.match(r'^\s*(?:\d+[.]|[IVX]+[.])',l)and not l.strip().isupper())
 elif ident=='pg13129':
  start=point(lines,r'^Tuo oli tytti Päivölässä')
  rs=line_records(lines,lang,lambda i,l:i>=start and bool(l.strip())and not l.strip().isupper())
 else:raise ValueError(ident)
 return[doc(rs,method='printed verse lines with structural headings removed',start_line=start+1)]
def documents():
 return json.loads((G/'documents.json').read_text())
def main():
 clock('CATALOG_BEFORE');books=json.loads((P/'BOOKS.json').read_text());docs=[];receipts=[]
 for q in books['sources']:
  dd=extract(q);docs+=dd
  receipts.append(dict(source=q['id'],documents=[dict(id=d['id'],records=len(d['records']),method=d['method'],first=d['records'][0],last=d['records'][-1])for d in dd]))
 assert len({d['genre']for d in docs})==8
 assert not {d['source_id']for d in docs if d['half']=='cal'}&{d['source_id']for d in docs if d['half']=='confirmation'}
 (G/'documents.json').write_text(canonical(docs)+'\n')
 save('CATALOG.json',dict(documents=[dict(id=d['id'],genre=d['genre'],language=d['lang'],half=d['half'],records=len(d['records']),method=d['method'])for d in docs],source_extracts=receipts,documents_sha256=sha(G/'documents.json'),menu_sha256=sha(P/'GENRES.md')))
 clock('STAGE1_CHECKPOINT',documents=len(docs))
if __name__=='__main__':main()
