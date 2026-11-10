"""Restore only task-owned public prose bodies and exact Git-pinned code."""
from sp1265_common import *
import html,urllib.request

def main():
 clock('restore_public_sources')
 for x in read(R/'PINS1265.json')['pins']:
  b=subprocess.check_output(['git','show',x['commit']+':'+x['original']]);assert sha(b)==x['sha256'];dest=ROOT/x['local']['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 for x in read(R/'BASELINE_PINS1265.json')['baseline']:
  b=subprocess.check_output(['git','show',x['commit']+':'+x['original']]);assert sha(b)==x['sha256'];(ROOT/x['local']['path']).write_bytes(b)
 rows=[]
 for book in read(R/'SOURCES1265.json')['books']:
  body=ROOT/book['body']['path']
  if body.exists():assert pin(body)==book['body'];rows.append(dict(id=book['id'],status='PRESENT'));continue
  raw=ROOT/book['raw']['path']
  if not raw.exists():
   req=urllib.request.Request(book['url'],headers={'User-Agent':'Mozilla/5.0 (public domain prose puzzle research)'})
   raw.write_bytes(urllib.request.urlopen(req,timeout=30).read())
  s=raw.read_text(encoding='utf-8-sig')
  if book['language']=='FI':
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
  else:
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
   ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35]
  write(body,ps);assert pin(body)==book['body'],'PUBLIC_BODY_CHANGED '+book['id'];rows.append(dict(id=book['id'],status='RESTORED'))
 dump('RESTORE1265',dict(utc=utc(),status='PASS',rows=rows,scope='Exact retained public prose-body hashes required; no historical or private answers.'))
if __name__=='__main__':main()
