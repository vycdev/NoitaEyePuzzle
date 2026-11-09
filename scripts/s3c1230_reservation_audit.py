"""Exact-name reservation replay; never opens PRESERVATION result payloads."""
from s3c1230_common import *
import unicodedata,html
PAT=re.compile(r'(?:^|_)RESERVATIONS(?:V\d+)?(?=\d|_|\.)|(?:^|_)RESERVATION(?=\d)',re.I)
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def audit(commit):
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines();nums=set();strings=set();titles=set();meta=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():visit(b,a)
  elif isinstance(x,list):
   for a in x:visit(a,k)
  elif type(x)==int and 0<x<100000:nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   if 'title'in k.lower():titles.add(norm(x))
   for m in re.findall(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m))
 for p in paths:
  name=Path(p).name
  if not(name.endswith('.json')and PAT.search(name)):continue
  steps=re.findall(r'(?:RESERVATIONS?).*?(\d{4})(?:\D|$)',name,re.I)
  if steps and int(steps[-1])>1229:continue
  raw=object_bytes(commit,p);visit(json.loads(raw));meta.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
 books=read(R/'SOURCES1230.json')['books'];checks=[]
 for b in books:
  bid=b['book'];ids=(bid not in nums)if isinstance(bid,int)else(bid not in strings and not any(bid in s for s in strings));checks.append(dict(book=bid,id_unreserved=ids,title_unreserved=norm(b['title'])not in titles))
 assert all(x['id_unreserved']and x['title_unreserved']for x in checks),checks
 candidates=[b for b in range(73746,74000)if b not in nums];selected=[b['book']for b in books if b['language']=='EN'];same=candidates[:2]==selected
 return dict(commit=commit,metadata=meta,checks=checks,first_unreserved_EN_candidates=candidates[:5],same_EN_selection_without_preservation_payloads=same)
def main():
 old=read(R/'RESERVATIONS1230.json');head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();rows=[audit(old['through_commit']),audit(head)];assert rows[0]['same_EN_selection_without_preservation_payloads']
 wrong=[x for x in old['metadata']if not PAT.search(Path(x['path']).name)]
 dump('RESERVATION_SCOPE_AUDIT1230',dict(utc=utc(),status='PASS_SOURCE_FRESHNESS',correct_filter=PAT.pattern,rows=rows,initial_misclassified_metadata=wrong,scope='Only exact-tokenRESERVATIONS filenames are read by this corrective code; no scientificpayloadorPRESERVATIONfile is opened.'))
 late=read(G/'source_late_audit.json');forbidden=[x for x in late['source_hits']if not PAT.search(Path(x['path']).name)]
 dump('SCOPE_QUALIFICATION1230',dict(utc=utc(),status='ACCESS_SCOPE_BREACH_DOCUMENTED',late_forbidden_paths=forbidden,initial_misclassified_metadata=wrong,cause='SubstringRESERVATION also matchesPRESERVATION. Initialmetadataaudit admitted olderpreservationreceipts; no1228/1229preservationpath was in its recorded initialsnapshot. The lateraudit didreadPRESERVATION1228.json, outside the allowedmetadata exception.',effect='Lateaudit scannedonly for fouralready-selected sourceIDs and foundnohit; it changedno model,seed,solver,budget,order orgrade. Correctexact-name replay proves thesameENselection atinitialsnapshot and allfourbooks ID/title-unreserved atinitialandlater snapshots. No fullycleanaccesshistory isclaimed.',raw_Eye_or_private_fixture_or_historical_answer_paths_opened_by_bad_filter=False,old_audits_and_freezes_preserved=True,correction=pin(R/'RESERVATION_SCOPE_AUDIT1230.json')))
 print('Exact reservation replay: all four sources qualify; initial EN choices unchanged; access-scope breach preserved.')
if __name__=='__main__':main()
