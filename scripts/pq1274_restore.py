"""Restore pinned public inputs and native worker without reserving new works."""
from pq1274_common import *
import html,urllib.request

def fetch_pin(p,url):
 path=ROOT/p['path']
 if not path.exists():
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
  path.write_bytes(urllib.request.urlopen(req,timeout=30).read())
 assert pin(path)==p,('PUBLIC_SOURCE_CHANGED',url)
 return path.read_text(encoding='utf-8-sig')

def run():
 clock('restore_before')
 for p in read(R/'PINS.json'):
  if not p['path'].startswith('generated/pq1274/frozen/'):continue
  b=subprocess.check_output(['git','show',p['commit']+':'+p['original']],timeout=30)
  assert hashlib.sha256(b).hexdigest()==p['sha256'];(ROOT/p['path']).write_bytes(b)
 for b in read(R/'SOURCES.json')['books']:
  clock('restore_source_before',id=b['id'])
  if (ROOT/b['body']['path']).exists():assert pin(ROOT/b['body']['path'])==b['body'];continue
  raw=fetch_pin(b['raw'],b['url'])
  if b['language']=='en':
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
   body=raw[lo.end():hi.start()]
  else:
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',raw,re.S)]
   ps=[v for v in ps if len(v)>160 and len(v.split())>25];body='\n\n'.join(ps)+'\n'
  (ROOT/b['body']['path']).write_text(body);assert pin(ROOT/b['body']['path'])==b['body']
 c=corpora()
 for lang in ('en','fi'):(G/f'corpus_{lang}.txt').write_text(' '.join(map(str,c[lang][0]))+' -1 '+' '.join(map(str,c[lang][1]))+'\n')
 clock('restore_compile_before');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/pq1274_native.cpp'),'-o',str(G/'native')],check=True,timeout=60)
 clock('restore_checkpoint')

if __name__=='__main__':run()
