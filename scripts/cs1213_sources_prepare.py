"""Fetch only pre-reserved public books; validate roles before plants."""
from cs1213_common import *
import urllib.request,html,unicodedata

def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def get(url,p):
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
 return p.read_bytes().decode('utf-8-sig')
def main():
 clock('stage0_sources');disk('sources');worker_policy('sources');res=read(R/'RESERVATIONS1213.json');audit=read(G/'reservation_audit.json');books=[];attempts=[];roles=['pilot','gate','gate','calibration','spare','panel','panel']
 candidates=[x for x in res['selected']if x['language']=='EN']+[dict(book=b,language='EN',role='candidate',url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt')for b in res['EN_replacement_candidates']]
 oldtitles=[]
 def titles(v):
  if isinstance(v,dict):
   for k,x in v.items():
    if k.lower()in ('title','work_title')and isinstance(x,str):oldtitles.append(norm(x))
    else:titles(x)
  elif isinstance(v,list):
   for x in v:titles(x)
 for row in audit['files']:
  raw=subprocess.check_output(['git','show',res['origin_commit']+':'+row['path']]);titles(json.loads(raw))
 for e in candidates:
  if len(books)>=7:break
  if not any(x['book']==e['book']for x in res['selected']):res['selected'].append(e)
  e['role']=roles[len(books)];dump('RESERVATIONS1213',res)
  try:
   raw=G/f'books/PG{e["book"]}.raw.txt';s=get(e['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
   h=s[:a.start()];lang=re.search(r'^Language:\s*(.+)',h,re.M)[1].strip();assert lang=='English',lang
   title=re.search(r'^Title:\s*(.+)',h,re.M)[1];assert norm(title)not in oldtitles,('TITLE_ALIAS',title)
   body=G/f'books/PG{e["book"]}.body.txt';body.write_text(s[a.end():z.start()]);books.append(e|dict(title=title,raw=pin(raw),body=pin(body)));print(e['book'],e['role'],title,flush=True)
  except Exception as ex:attempts.append(dict(book=e['book'],error=repr(ex)))
 fi=[x for x in res['selected']if x['language']=='FI' and x['role']!='unavailable_404']
 for e in fi:
  w=e['book'][3:];stem=w.replace('/','_')
  try:
   ip=G/f'books/{stem}.index.html';s=get(e['url'],ip);title=html.unescape(re.search('<title>(.*?)</title>',s,re.S)[1]);assert norm(title)not in oldtitles,('TITLE_ALIAS',title)
   raw=G/f'books/{stem}.raw.txt';txt=get('https://runeberg.org/download.pl?mode=ocrtext&work='+w,raw);assert len(txt)>10000 and '<html'not in txt[:500].lower()
   body=G/f'books/{stem}.body.txt';body.write_text(html.unescape(re.sub('<[^>]+>',' ',txt)));books.append(e|dict(title=title,index=pin(ip),raw=pin(raw),body=pin(body)));print(w,e['role'],len(txt),flush=True)
  except Exception as ex:attempts.append(dict(book=e['book'],error=repr(ex)))
 for lang in ('EN','FI'):
  for role,n in [('pilot',1),('gate',2),('calibration',1),('spare',1),('panel',2)]:assert sum(x['language']==lang and x['role']==role for x in books)>=n,(lang,role,attempts)
 res.update(provisional=False,validated_utc=utc(),no_plants=True);dump('RESERVATIONS1213',res);dump('SOURCES1213',dict(utc=utc(),status='VALIDATED',books=books,attempts=attempts,title_alias_check=True,all_roles_fresh=True,source_law='Inherited segmented word-boundary tree/mask/copied-core A27 law. Finnish periodical volumes are separate source works; OCR and period spelling retained.'))
 clock('stage0_complete');checkpoint('stage0 validated fresh role-disjoint public sources')
if __name__=='__main__':main()
