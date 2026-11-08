from m107_1211_sources_prepare import *
def main():
 res=read(R/'RESERVATIONS1211.json');meta=(G/'reservation_metadata.txt').read_text();books=[];attempts=[]
 roles=['pilot','gate','gate','calibration','spare','panel','panel']
 for e in [x for x in res['selected']if x['language']=='EN']:
  if len(books)==7:break
  b=e['book'];raw=G/f'books/PG{b}.raw.txt'
  try:s=get(e['url'],raw)
  except Exception as err:attempts.append(dict(book=b,status=str(err)));continue
  a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s)
  if not a or not z:continue
  h=s[:a.start()];lang=re.search(r'^Language:\s*(.+)',h,re.M)[1]
  if lang.strip()!='English':attempts.append(dict(book=b,status='NOT_ENGLISH',language=lang));continue
  e['role']=roles[len(books)];dump('RESERVATIONS1211',res);body=G/f'books/PG{b}.body.txt';body.write_text(s[a.end():z.start()]);books.append(e|dict(title=re.search(r'^Title:\s*(.+)',h,re.M)[1],raw=pin(raw),body=pin(body)));print(b,e['role'],flush=True)
 works=['taiteenhi','suurirusu','sejaekm','skpikakuvi','uudempi','vuosisata','opaskorkea','kanootissa','hnmatkani','aura/1880','kymi/1900']
 used=0
 for w in works:
  if used==7:break
  # Reserve possible replacements before any text plant (and before fetch).
  if not any(x['book']=='RB:'+w for x in res['selected']):res['selected'].append(dict(book='RB:'+w,role='candidate',language='FI',url='https://runeberg.org/'+w+'/'));dump('RESERVATIONS1211',res)
  e=next(x for x in res['selected']if x['book']=='RB:'+w);ip=G/('books/'+w.replace('/','_')+'.index.html');raw=G/('books/'+w.replace('/','_')+'.raw.txt')
  try:
   s=get('https://runeberg.org/'+w+'/',ip);title=html.unescape(re.search('<title>(.*?)</title>',s,re.S)[1]);txt=get('https://runeberg.org/download.pl?mode=ocrtext&work='+w,raw)
  except Exception as err:attempts.append(dict(book=w,status=str(err)));continue
  if len(txt)<10000 or '<html'in txt[:500].lower():attempts.append(dict(book=w,status='NO_OCR',bytes=len(txt)));continue
  assert norm(title)not in norm(meta),title
  e['role']=roles[used];dump('RESERVATIONS1211',res);body=G/('books/'+w.replace('/','_')+'.body.txt');body.write_text(html.unescape(re.sub('<[^>]+>',' ',txt)));books.append(e|dict(title=title,index=pin(ip),raw=pin(raw),body=pin(body)));used+=1;print(w,e['role'],len(txt),flush=True)
 assert len(books)==14,(len(books),attempts)
 res.update(provisional_FI_urls=False,validated_utc=utc(),plants_exist=False);dump('RESERVATIONS1211',res);dump('SOURCES1211',dict(utc=utc(),status='VALIDATED',books=books,attempts=attempts,source_law='Unchanged segmented word-boundary tree/mask/copied-core law; A27 normalization; original spelling/OCR retained.',all_roles_fresh=True));clock('stage0_validated');checkpoint('stage0 verified role-disjoint source books before plants')
if __name__=='__main__':main()
