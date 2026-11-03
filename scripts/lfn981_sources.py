from lfn981_common import *
import urllib.request,unicodedata
META=['results/marathon66_20261103/SOURCES.json','results/marathon67_974_20261103/SOURCES.json','results/free_naming_crib_972_20261103/PILOT_FREEZE.json','results/fn_redteam_976_20261103/RUN_FREEZE.json','results/lm_tied_one_978_20261103/BASELINE_BOOKS.json','results/lm_tied_one_978_20261103/MODEL_FREEZE.json']
def prior():
 ids=set();hashes=set()
 def walk(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():walk(b,a)
  elif isinstance(x,list):
   for y in x:walk(y,k)
  elif isinstance(x,int)and k in ['book','book_id','books','excluded_ids','excluded']:ids.add(x)
  elif isinstance(x,str):
   if re.fullmatch('[a-f0-9]{64}',x):hashes.add(x)
   for v in re.findall(r'(?:pg|epub/|A27_|A30_|text)(\d+)',x):ids.add(int(v))
 for p in META:walk(read(ROOT/p))
 return ids,hashes
def main():
 clock('sources_before');t=time.monotonic();ids,hashes=prior();rows=[];chosen=[]
 write(R/'SOURCE_FREEZE.json',dict(candidate_order=list(range(31003,31041)),selection='first8 English books with >30000 normalized characters, ID and both normalization hashes disjoint from968/972/974/976/978 metadata',metadata={p:sha(ROOT/p)for p in META},stages=dict(whole_and_ladder='first4',gate='next4'),before_plants=True))
 for bid in range(31003,31041):
  if bid in ids:rows.append(dict(book=bid,rejected='historical ID'));continue
  p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  try:
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=35).read())
   raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
   assert start and end and lang and lang[1].strip()=='English','metadata language'
   body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ABC);assert len(text)>30000,'short'
   normalized=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^a-z]+',' ',body).split()).encode()).hexdigest()
   assert normalized not in hashes and collapsed not in hashes,'historical normalized hash'
   (G/'books'/f'A27_{bid}.txt').write_text(text);title=re.search(r'^Title:\s*(.*)',raw,re.M)
   row=dict(book=bid,title=title[1].strip()if title else'',url=url,language='English',normalized_sha256=normalized,collapsed_sha256=collapsed,raw_sha256=sha(p),characters=len(text));rows.append(row);chosen.append(bid)
   print('source',bid,row['title'],flush=True)
  except Exception as e:rows.append(dict(book=bid,rejected=str(e)))
  if len(chosen)==8:break
 assert len(chosen)>=4,'source pool exhausted'
 write(R/'SOURCES.json',dict(rows=rows,pilot=chosen[:4],gate=chosen[4:8],excluded_ids=sorted(ids),all_selected_ID_and_normalized_hashes_fresh=True,scope='Verbatim normalized public prose windows concatenated at artificial seams to impose Eye geometry; no continuous-document claim.976 reuses972 books.'))
 charge('fetch_sources',time.monotonic()-t);clock('sources_checkpoint',books=chosen)
if __name__=='__main__':main()
