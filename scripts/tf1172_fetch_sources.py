"""Regenerate the exact reserved public source bytes, without choosing new books."""
from tf1172_common import *
import urllib.request,unicodedata

def main():
 rows=read(R/'SOURCES1172.json')['books']
 if(R/'MENU_SOURCE_SUPPLEMENT1172.json').exists():rows+=read(R/'MENU_SOURCE_SUPPLEMENT1172.json')['books']
 for row in rows:
  paths=[ROOT/row[k]['path']for k in ('raw','normalized','body')]
  if all(p.exists()and pin(p)==row[k]for k,p in zip(('raw','normalized','body'),paths)):continue
  raw=urllib.request.urlopen(row['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==row['raw']['sha256'],('PUBLIC_SOURCE_BYTES_CHANGED',row['book'])
  s=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z;body=s[a.end():z.start()];normalized=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body.lower()).encode('ascii','ignore').decode()).strip()
  paths[0].write_bytes(raw);paths[1].write_text(normalized);paths[2].write_text(body)
  assert all(pin(p)==row[k]for k,p in zip(('raw','normalized','body'),paths))
 print('EXACT_RESERVED_PUBLIC_SOURCES_PASS',len(rows))
if __name__=='__main__':main()
