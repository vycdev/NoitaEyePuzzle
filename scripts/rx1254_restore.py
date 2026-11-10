"""Restore missing public source paragraph bodies into the owned1254bulk tree."""
from rx1254_common import *
import urllib.request,html

def restore():
 rows=[];meta=read(R/'PUBLIC_RESTORE1254.json')
 for b in read(R/'SOURCES1254.json')['books']:
  bp=ROOT/b['body']['path']
  if bp.exists():assert pin(bp)==b['body'];continue
  info=next(x for x in meta['books'] if x['id']==b['id']);u=info['restore_url'];raw=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (public domain Noita puzzle source replay)'}),timeout=30).read();rp=G/'books'/('restore_'+sha(b['id'].encode())[:12]+'.raw');rp.write_bytes(raw);s=raw.decode('utf-8-sig')
  if b['language']=='EN':
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35]
  else:
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
  temp=G/'books'/('restored_'+sha(b['id'].encode())[:12]+'.json');write(temp,ps);assert pin(temp)['sha256']==b['body']['sha256'],'PUBLIC_BODY_CHANGED '+b['id'];bp.write_bytes(temp.read_bytes());rows.append(dict(id=b['id'],body=pin(bp)))
 return rows
if __name__=='__main__':print(json.dumps(restore()))
