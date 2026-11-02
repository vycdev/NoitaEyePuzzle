"""Public-source fetch only; no card statistics."""
from runtime911 import *
import urllib.request,urllib.parse,shutil
SOURCES=[
 ('ship_logs','en','cal',8106),('ship_logs','en','confirmation',15777),
 ('expedition','en','cal',11579),('expedition','en','confirmation',5199),
 ('diaries','en','cal',4200),('diaries','en','confirmation',41218),
 ('cumulative_tales','en','cal',7439),('cumulative_tales','en','confirmation',14241),
 ('refrain_ballads','en','cal',9405),('refrain_ballads','en','confirmation',20624),
 ('runic_epic','fi','cal',7000),('runic_epic','fi','confirmation',48380),
 ('runic_epic','en','cal',5186),('runic_epic','en','confirmation',25953),('runic_epic','en','confirmation',33089),
 ('runic_songs','fi','cal',7078),('runic_songs','fi','confirmation',13129),('litanies','en','confirmation',62988)]
LITANIES=[('cal','The_Litany_of_the_Blessed_Virgin'),('cal','The_Litany_of_the_Most_Holy_Name_of_Jesus')]
def get(url,path):
 errors=[]
 for attempt in range(3):
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'PublicDocumentResearch/911 (no login)'})
   with urllib.request.urlopen(req,timeout=35)as r:data=r.read()
   path.write_bytes(data);return errors
  except Exception as e:errors.append(dict(attempt=attempt+1,error=str(e)))
 raise RuntimeError((url,errors))
def main():
 clock('MENU_FETCH_BEFORE');folder=G/'sources';folder.mkdir(exist_ok=True);out=[]
 expected={x['id']:x['sha256']for x in json.loads((P/'BOOKS.json').read_text())['sources']}if(P/'BOOKS.json').exists()else{}
 for genre,lang,half,num in SOURCES:
  path=folder/f'pg{num}.txt';url=f'https://www.gutenberg.org/cache/epub/{num}/pg{num}.txt'
  local={7000:'kalevala_finnish_pg7000.txt',5186:'kalevala_english_pg5186.txt'}.get(num)
  errors=[]
  if local:shutil.copyfile(ROOT/'data/reference_texts'/local,path)
  elif not path.exists():errors=get(url,path)
  if f'pg{num}'in expected:assert sha(path)==expected[f'pg{num}'],('public source bytes changed',num)
  text=path.read_text(encoding='utf-8-sig');assert 'Gutenberg' in text[:5000],num
  title=next((l for l in text.splitlines()if l.startswith('Title:')),'TITLE_NOT_IN_HEADER')
  out.append(dict(id=f'pg{num}',genre=genre,language=lang,half=half,url=url,local_copy=local,path=str(path.relative_to(ROOT)),sha256=sha(path),bytes=path.stat().st_size,title=title,download_errors=errors))
  print(num,title,flush=True)
 for half,title in LITANIES:
  ident='litany_'+title;url='https://en.wikisource.org/wiki/A_Manual_of_Prayers_for_the_Use_of_the_Catholic_Laity/'+title
  path=folder/(ident+'.html');errors=get(url,path)if not path.exists()else[]
  if ident in expected:assert sha(path)==expected[ident],('public source bytes changed',ident)
  out.append(dict(id=ident,genre='litanies',language='en',half=half,url=url,path=str(path.relative_to(ROOT)),sha256=sha(path),bytes=path.stat().st_size,title=title,download_errors=errors))
 save('BOOKS.json',dict(menu_sha256=sha(P/'GENRES.md'),sources=out,split='whole works; complete named tales are documents; no calibration/confirmation overlap',retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 clock('STAGE1_FETCH_CHECKPOINT',documents=len(out))
if __name__=='__main__':main()
