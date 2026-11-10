"""Restore only owned pinned public bodies and Git-pinned dependencies."""
from sp1265_common import *
import html,urllib.request

def main():
 clock('restore_public_sources');lookup={}
 for fn,field in [('PINS1261','pins'),('BASELINE_PINS1261','baseline')]:
  for x in read(ROOT/'results/tcwidefix_1261_20261110'/(fn+'.json'))[field]:lookup[Path(x['original']).name]=x
 for x in read(R/'PINS1265.json')['frozen_dependencies']:
  dest=ROOT/x['path']
  if dest.exists():assert pin(dest)==x;continue
  old=lookup[dest.name];b=subprocess.check_output(['git','show',old['commit']+':'+old['original']]);assert sha(b)==x['sha256'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 rows=[]
 for b in read(R/'SOURCES1265.json')['books']:
  body=ROOT/b['body']['path']
  if body.exists():assert pin(body)==b['body'];rows.append(dict(id=b['id'],status='PRESENT'));continue
  raw=ROOT/b['raw']['path'];raw.parent.mkdir(parents=True,exist_ok=True)
  if not raw.exists():raw.write_bytes(urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public domain prose puzzle research)'}),timeout=30).read())
  s=raw.read_text(encoding='utf-8-sig')
  if b['language']=='FI':
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
  else:
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()])if len(v)>200 and len(v.split())>35]
  write(body,ps);assert pin(body)==b['body'],'PUBLIC_BODY_CHANGED';rows.append(dict(id=b['id'],status='RESTORED'))
 dump('RESTORE1265',dict(utc=utc(),status='PASS',rows=rows))
if __name__=='__main__':main()
