"""Correct book freshness using permitted reservation metadata only."""
from m109_1222_stage0 import fetch,norm
from m109_1222_common import *
import html,unicodedata
def main():
 clock('source_refresh');inherited=Path('/Users/vycdev/code/NoitaEyePuzzle/generated/ic1219/reservation_audit.json');audit=read(inherited);nums=set(audit['numeric_union']);strings=set(audit['strings']);titles=set(audit['titles']);meta=[pin(inherited)]
 def visit(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():visit(b,a)
  elif isinstance(x,list):
   for a in x:visit(a,k)
  elif type(x)==int and 0<x<100000 and any(z in k.lower()for z in('book','reserved','union','english','finnish')):nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   if'title'in k.lower():titles.add(norm(x))
   for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
 for path in('results/isocopy_1219_20261109/RESERVATIONS1219.json','results/isocopy_1219_20261109/SOURCES1219.json','results/copyspan_1221_20261109/RESERVATIONS1221.json','results/copyspan_1221_20261109/SOURCES1221.json','results/cribjob_1218_20261109/RESERVATIONS1218.json','results/cribjob_1218_20261109/SOURCES1218.json','results/cribjob2_1220_20261109/SOURCE_REPLAY1220.json'):
  p=ROOT/path;visit(read(p));meta.append(pin(p))
 old=read(R/'SOURCES1222.json')['books'];overlap=[b['book']for b in old if(type(b['book'])is int and b['book']in nums)or(type(b['book'])is str and b['book']in strings)or norm(b['title'])in titles]
 dump('SOURCE_OVERLAP1222',dict(utc=utc(),initial_books_overlapping_prior_reservations=overlap,initial_receipts_preserved=True,initial_FI_independence_credit=False,interpretation_fix='Book-onlycopyspan1221reservation/source metadata is permitted; noSKELETON1221/S2c/cs1221implementationorgeneratedpathopened. Published1220SOURCE_REPLAYconfirmsreuseoffrozen1218sources; nocj1220dataorjobslotread.',prior_metadata=meta))
 # Ban our own old draws as candidates too, then keep only the independently
 # disjoint EN role allocations if their IDs and titles pass the prior audit.
 books=[b for b in old if b['language']=='EN'and b['book']not in overlap];assert len(books)==6,'EN_FRESHNESS_NEEDS_REPLACEMENT'
 for b in old:visit(b)
 cat=(G/'books/catalog.html').read_text();candidates=[]
 for row in re.findall(r'<tr\b.*?</tr>',cat,re.S):
  if'alt="fi"'not in row or'alt="Book"'not in row:continue
  m=re.search(r'<a href="/([^".]+?)/">([^<]+)</a>',row)
  if m and'RB:'+m[1]not in strings and norm(m[2])not in titles and m[1]not in('tekasana','fisv1968','fiet1971','biblia-fi','raamattu','kalevala','pieni'):candidates.append('RB:'+m[1])
 roles=['panel','panel','pilot','gate','gate','contrast'];res=dict(utc=utc(),prior_metadata=meta,selected=[],numeric_union_count=len(nums),prior_strings_count=len(strings),initial_overlap=overlap,books_reserved_before_draws=True,no_new_plants=True,scope='Permittedinherited1204-1218auditplus1219and1221bookmetadata;1220reusespublished1218sources. Forbiddenimplementation/geometry/jobpathsnotopened.');dump('RESERVATIONS_REFRESH1222',res);attempts=[];n=0
 for bid in candidates:
  assert clock('source_refresh_fetch')<(DEADLINE-START).total_seconds()-1800
  e=dict(book=bid,language='FI',role=roles[n],url='https://runeberg.org/'+bid[3:]+'/');res['selected'].append(e);dump('RESERVATIONS_REFRESH1222',res)
  try:
   stem=bid[3:].replace('/','_');idx=fetch(e['url'],G/f'books/{stem}.index.html');assert'lang="fi"'in idx;title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);raw=G/f'books/{stem}.raw.txt';s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+bid[3:],raw);assert'<html'not in s[:500].lower();text=html.unescape(re.sub('<[^>]+>',' ',s));assert len(text)>20000 and norm(title)not in titles and norm(title)not in[norm(b['title'])for b in books]
   tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k]for k in('ja','että','och','det','the','and')};assert counts['ja']>=20 and counts['että']>=2 and counts['ja']>4*(counts['och']+1)
   body=G/f'books/{stem}.body.txt';body.write_text(text);books.append(e|dict(title=title,raw=pin(raw),body=pin(body),content_counts=counts));n+=1;dump('SOURCES_REFRESH1222',dict(utc=utc(),books=books,attempts=attempts,status='PROVISIONAL'));print('FRESH_FI',bid,title,counts,flush=True)
   if n==6:break
  except Exception as ex:e['role']='rejected_candidate';attempts.append(dict(book=bid,error=repr(ex)))
 assert n==6
 res.update(complete=True,validated_books=[b['book']for b in books],zero_overlap=True);dump('RESERVATIONS_REFRESH1222',res);dump('SOURCES_REFRESH1222',dict(utc=utc(),books=books,attempts=attempts,status='CONTENT_VERIFIED_DISJOINT_1204_1221',initial_FI_overlap_preserved=True));checkpoint('stage5 source freshness correction before second-round freeze')
if __name__=='__main__':main()
