"""Validate and fetch reserved public books before any plant is made."""
from m107_1211_common import *
import urllib.request,html,unicodedata,difflib

def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def get(url,p):
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
 return p.read_bytes().decode('utf-8-sig')
def main():
 clock('validate_reserved_books');disk('sources');worker_policy('sources');res=read(R/'RESERVATIONS1211.json');audit=read(G/'reservation_audit.json');meta=(G/'reservation_metadata.txt').read_text();books=[];attempts=[]
 for e in res['selected']:
  b=e['book'];r=e['role'];lang=e['language']
  if lang=='EN':
   raw=G/f'books/PG{b}.raw.txt';s=get(e['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
   head=s[:a.start()];title=re.search(r'^Title:\s*(.+)',head,re.M)[1];language=re.search(r'^Language:\s*(.+)',head,re.M)[1]
   if language!='English':attempts.append(dict(book=b,status='NOT_ENGLISH',language=language));continue
   body=G/f'books/PG{b}.body.txt';body.write_text(s[a.end():z.start()]);books.append(e|dict(title=title,raw=pin(raw),body=pin(body)))
  else:
   work=b[3:];ip=G/f'books/{work}.index.html';s=get(e['url'],ip);title=html.unescape(re.search('<title>(.*?)</title>',s,re.S)[1]);assert norm(title)not in norm(meta),title
   raw=G/f'books/{work}.raw.txt';url='https://runeberg.org/download.pl?mode=ocrtext&work='+work;txt=get(url,raw);assert len(txt)>10000 and '<html'not in txt[:500].lower();body=G/f'books/{work}.body.txt';body.write_text(html.unescape(re.sub('<[^>]+>',' ',txt)));books.append(e|dict(title=title,index=pin(ip),raw=pin(raw),body=pin(body),url=url))
  dump('SOURCES1211',dict(utc=utc(),books=books,attempts=attempts,stage='VALIDATING',no_plants=True))
 # If a reserved English work is another language, fill its role using the
 # prospective unreserved spare candidate list; reserve BEFORE download.
 for role in ['pilot','gate','gate','calibration','spare','panel','panel']:
  required=2 if role in('gate','panel')else 1
  if sum(x['language']=='EN'and x['role']==role for x in books)>=required:continue
  for b in range(30016,30120):
   if b in audit['numeric_union']or any(x['book']==b for x in res['selected']):continue
   e=dict(book=b,role=role,language='EN',url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt');res['selected'].append(e);res['updated_utc']=utc();dump('RESERVATIONS1211',res)
   try:s=get(e['url'],G/f'books/PG{b}.raw.txt')
   except Exception as err:attempts.append(dict(book=b,status=str(err)));continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s)
   if not a or not z or 'English'not in re.search(r'^Language:\s*(.+)',s[:a.start()],re.M)[1]:attempts.append(dict(book=b,status='NOT_ENGLISH'));continue
   body=G/f'books/PG{b}.body.txt';body.write_text(s[a.end():z.start()]);books.append(e|dict(title=re.search(r'^Title:\s*(.+)',s,re.M)[1],raw=pin(G/f'books/PG{b}.raw.txt'),body=pin(body)));break
 for l in('EN','FI'):
  for role,n in [('pilot',1),('gate',2),('calibration',1),('spare',1),('panel',2)]:assert sum(x['language']==l and x['role']==role for x in books)>=n,(l,role)
 res.update(provisional_FI_urls=False,validated_utc=utc(),plants_exist=False);dump('RESERVATIONS1211',res);dump('SOURCES1211',dict(utc=utc(),status='VALIDATED',books=books,attempts=attempts,source_law='Unchanged segmented word-boundary tree/mask/copied-core law, A27 normalized; spelling and OCR errors retained.',all_roles_fresh=True));clock('stage0_validated');checkpoint('stage0 source roles validated before synthetic plants')
if __name__=='__main__':main()
