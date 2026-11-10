"""Independent source-boundary audit after every case output has been sealed."""
from aj1241_common import *

def normalize(s):return ' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split())

def main():
 clock('source_qa_start');books={b['book']:b for b in read(R/'SOURCES1241.json')['books']};sealed=set()
 for f in [R/'PILOT_SEAL_1200_1241.json',*R.glob('TAIL_SEAL_*_1241.json')]:sealed.update(c['label']for c in read(f)['outputs'])
 cases=read(G/'pilot_cases.json')
 for f in sorted(G.glob('tail*_cases.json')):cases+=read(f)
 rows=[];body_cache={};alphabet='abcdefghijklmnopqrstuvwxyz '
 for c in cases:
  assert c['label']in sealed,'UNSEALED_CASE_SOURCE_AUDIT_FORBIDDEN'
  ap=ROOT/c['answer']['path'];assert pin(ap)==c['answer'];a=read(ap);assert 1241000000000<=a['seed']<=1241009999999
  ip=read(ROOT/c['input']['path']);prefix_verified=0;agree=total=0
  for b,p in enumerate(a['opening_provenance']['provenance']):
   book=books[p['book']];assert book['role']=='development'
   if p['book']not in body_cache:
    assert pin(ROOT/book['body']['path'])==book['body'];body_cache[p['book']]=(ROOT/book['body']['path']).read_text()
   raw=body_cache[p['book']];off=p['offset'];assert re.search(r'\n[ \t]*\n[ \t\n]*$',raw[:off]),'NOT_A_REAL_PARAGRAPH_BOUNDARY'
   natural=normalize(raw[off:off+2048]);opening=a['opening_provenance']['letters'][b]
   assert natural[:12]==opening==''.join(alphabet[v]for v in a['latent'][b][:12])==''.join(alphabet[v]for v in ip['OT12'][b]);prefix_verified+=1
   stop=min(24,len(natural));total+=max(0,stop-12);agree+=sum(alphabet[a['latent'][b][t]]==natural[t]for t in range(12,stop))
  rows.append(dict(case=c['label'],kind=c['kind'],body_prefixes_verified=prefix_verified,natural_following_characters_compared=total,natural_following_characters_equal=agree))
 dump('SOURCE_QA1241',dict(utc=utc(),rows=rows,verified_body_prefixes=sum(r['body_prefixes_verified']for r in rows),following_equal=sum(r['natural_following_characters_equal']for r in rows),following_compared=sum(r['natural_following_characters_compared']for r in rows),status='PREFIX_BOUNDARIES_PASS',construction='One book per packet. Natural12-character tree strings are inserted into independent1238source windows before copy/palindrome/bridge edits; positions12onward are not taken from the same paragraph as the inserted tree string.',qualification='A source-law audit, not a new experiment or a regrade. Only a future paired fresh comparison can establish whether this splice affects decoder power. No Eye input opened.'));clock('source_qa_complete')
if __name__=='__main__':main()
