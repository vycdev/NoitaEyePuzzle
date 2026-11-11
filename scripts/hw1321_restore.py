"""Restore pinned HEAVYMOVE public source bodies, without selecting new works.

Run this instead of reserve on a later replay. Existing reservations are kept;
all downloaded bodies must match the committed SHA256 and size before use.
"""
from hw1321_run import *
import urllib.request

def download(url,path):
 path=Path(path)
 if not path.exists():
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
  path.write_bytes(urllib.request.urlopen(req,timeout=30).read())
 return path.read_text(encoding='utf-8-sig')
def run():
 for b in read(R/'RESERVATIONS.json')['books']:
  raw=ROOT/b['raw']['path'];s=download(b['url'],raw);assert pin(raw)==b['raw']
  if b['id'].startswith('WS:'):
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)]
   body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'
  else:
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;body=s[lo.end():hi.start()]
   if'metadata'in b:
    p=ROOT/b['metadata']['path'];download('https://www.gutenberg.org/ebooks/'+b['id'].split(':')[1],p);assert pin(p)==b['metadata']
  dest=ROOT/b['body']['path'];dest.write_text(body);assert pin(dest)==b['body']
 print('PINNED_PUBLIC_SOURCES_RESTORED',flush=True)
if __name__=='__main__':run()
