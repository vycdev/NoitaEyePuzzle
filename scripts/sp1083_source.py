"""Pinned joined-prose generator, with an explicit source alphabet."""
from sp1083_models import *
_nodes=[n for n in ast.parse((ROOT/'scripts/rt1065_controls.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name in ['opening','lcp','plaintext']or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets)]
src=ast.unparse(ast.Module(body=_nodes,type_ignores=[])).replace('def plaintext(seed, corpus=None):','def plaintext(seed, corpus=None, alphabet=ALPH):').replace("'abcdefghijklmnopqrstuvwxyz '.index(c)",'alphabet.index(c)')
exec(compile(src,'pinned_source1083','exec'),globals())
_nodes=[n for n in ast.parse((ROOT/'scripts/st1081_nulls.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name in ['canon','opening_ok','windows','shifted_pairs','exclusion','make_null']]
exec(compile(ast.Module(body=_nodes,type_ignores=[]),'pinned_null1083','exec'),globals())
_nodes=[n for n in ast.parse((ROOT/'scripts/st1081_certificates.py').read_text()).body if isinstance(n,ast.FunctionDef)]
exec(compile(ast.Module(body=_nodes,type_ignores=[]),'pinned_cert1083','exec'),globals())
def source_join(T,q,seed,corpus,alphabet=ALPH):
 pt,provenance=plaintext(seed,corpus,alphabet);rng=random.Random(seed+5000);ref=encode(T,q,pt)[0];joins=[]
 pt[1][29:32]=pt[0][29:32];pt[1][37:49]=pt[0][37:49]
 for start,end in [(24,29),(32,37)]:
  state=q
  for a in pt[1][:start]:state=T[state][a]
  for attempt in range(10000):
   off=rng.randrange(len(corpus)-4);part=[alphabet.index(c)for c in corpus[off:off+5]]
   if start==24 and part[0]in [pt[0][24],pt[2][24]]:continue
   s=state;em=[]
   for a in part:s=T[s][a];em.append(s)
   if em[-1]==ref[end-1]and all(a!=b for a,b in zip(em[:-1],ref[start:end-1])):
    pt[1][start:end]=part;joins.append(dict(body=1,start=start,length=5,offset=off,attempts=attempt+1));break
  else:raise RuntimeError('Frozen10000joined-prose bridge cap; no book/key redraw')
 ct=encode(T,q,pt);mask=''.join('='if a==b else'!'for a,b in zip(ct[0][:49],ct[1][:49]));assert mask=='='*24+'!'*4+'='*4+'!'*4+'='*13 and opening_ok(ct)
 return pt,dict(base_windows=provenance,bridges=joins,law='SOURCE_JOIN_FREEZE1079 with explicit alphabet only; same49mask.')
ALPHABETS={'A27':ALPH,'FI29':'abcdefghijklmnopqrstuvwxyzäö ','EN32':ALPH+".,;:?"}
def fetch(bid,kind):
 p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():
  with urllib.request.urlopen(url,timeout=25)as f:p.write_bytes(f.read())
 raw=p.read_bytes();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)',s,re.M);lang=re.search(r'^Language:\s*(.+)',s,re.M);start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',s);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s);assert start and end,'MissingPGboundaries';body=unicodedata.normalize('NFC',s[start.end():end.start()].lower())
 if kind!='FI29':body=unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode()
 else:body=body.replace('å','a')
 norm=re.sub('[^'+re.escape(ALPHABETS[kind].replace(' ',''))+']+',' ',body).strip();norm=re.sub(' +',' ',norm);ratio=sum(len(z)>55 for z in body.splitlines())/max(1,sum(bool(z.strip())for z in body.splitlines()));assert len(norm)>=25000,'Short source';assert ratio>=.45,'Insufficient prose formatting';wanted='Finnish'if kind=='FI29'else'English';assert lang and lang[1].strip()==wanted,'Wrong language';np=G/f'books/{kind}_{bid}.txt';np.write_text(norm)
 return dict(book=bid,title=title[1].strip()if title else None,language=wanted,url=url,raw=pin(p),normalized=pin(np),characters=len(norm),long_line_fraction=ratio,collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),normalized_newline_sha256=hashlib.sha256((norm+'\n').encode()).hexdigest())
def sources(kind,tag,count=4):
 dest=R/f'{tag}_SOURCE1083.json'
 if dest.exists():return read(dest)['books']
 res=read(R/'RESERVATIONS1083.json');foreign=read(G/'foreign_union1083.json');old=set(foreign['hashes']);taken=set(foreign['ids']);
 for p in R.glob('*_SOURCE1083.json'):taken.update(read(p)['used_ids'])
 pool=res['finnish_reserved_ids'if kind=='FI29'else'english_reserved_ids'];books=[];bad=[]
 for bid in pool:
  if bid in taken:continue
  try:
   b=fetch(bid,kind);hs={b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']};assert not hs&old,'Prior hash collision';books.append(b);taken.add(bid);print('SOURCE',kind,tag,bid,b['title'],flush=True)
   if len(books)==count:break
  except Exception as e:bad.append(dict(book=bid,error=repr(e)))
 write(dest,dict(before_cohort_plants=True,kind=kind,books=books,used_ids=[b['book']for b in books],rejected=bad));assert len(books)==count,'Reserved public source pool exhausted';return books
