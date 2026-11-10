"""Rebuild the exact step1264 public prose bodies and frozen puzzle definitions.

This only prepares ignored inputs. It never changes the original protocol or
receipts and never runs an Eye decoder. Later replay needs a fresh execution
clock in an isolated copy, preserving every scientific setting and seed.
"""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
import hashlib,html,json,re,subprocess,urllib.request
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/rw1264';R=ROOT/'results/retwidth_1264_20261110'
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (public prose puzzle replay)'})
 return urllib.request.urlopen(req,timeout=30).read()
def main():
 for d in ('frozen','books','tmp','cache'):(G/d).mkdir(parents=True,exist_ok=True)
 (G/'.gitignore').write_text('*\n')
 p=json.loads((R/'PROTOCOL.json').read_text());rev=p['base_git'];rows=[]
 for f in p['pinned_files']:
  name=Path(f['path']).name
  source=('results/overlap_1251_20261110/REBUILT_CONTRACT.json' if name=='REBUILT_CONTRACT.json' else 'results/retcopy_1263_20261110/PROTOCOL.json' if name=='PROTOCOL1263.json' else 'scripts/'+name)
  b=subprocess.check_output(['git','show',rev+':'+source]);assert sha(b)==f['sha256'],source
  dest=ROOT/f['path'];dest.write_bytes(b);rows.append(dict(path=f['path'],sha256=sha(b),source=rev+':'+source))
 for book in p['books']:
  dest=ROOT/book['body']['path']
  if dest.exists() and sha(dest.read_bytes())==book['body']['sha256']:continue
  # Prose bodies, rather than dynamic provider HTML/headers, are scientific inputs.
  text=fetch(book['url']).decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
  if book['language']=='en':
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert lo and hi
   body=text[lo.end():hi.start()]
  else:
   paras=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',text,re.S)]
   body='\n\n'.join(v for v in paras if len(v)>160 and len(v.split())>25)+'\n'
  b=body.encode();assert sha(b)==book['body']['sha256'],'PUBLIC_SOURCE_CHANGED: '+book['id']
  dest.write_bytes(b);rows.append(dict(path=book['body']['path'],sha256=sha(b),source=book['url']))
 (G/'REBUILD_RECEIPT.json').write_text(json.dumps(dict(rows=rows,all_exact=True),indent=2)+'\n')
 print('Exact frozen definitions and four public prose bodies prepared; no controls run.')
if __name__=='__main__':main()
