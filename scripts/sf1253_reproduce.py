"""Restore public dependencies and reproduce pilot hashes without search/answer reads."""
from sf1253_stage0 import *
from sf1253_model import plant

def main():
 # Reproduction can run after the historical experiment's deadline. No solver call.
 sources=read(R/'SOURCES1253.json');restored=[]
 for book in sources['books']:
  raw=ROOT/book['raw']['path'];body=ROOT/book['body']['path']
  if not raw.exists():
   assert '--fetch-sources'in sys.argv,'Use --fetch-sources to restore missing public prose'
   fetched,h=fetch(book['url'],raw.name);assert fetched==raw
  assert pin(raw)==book['raw'];h=raw.read_text(encoding='utf-8-sig')
  if book['language']=='FI':
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
  else:
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',h);hi=re.search(r'\*\*\* END OF .*?\*\*\*',h)
   ps=[v for v in re.split(r'\n\s*\n',h[lo.end():hi.start()])if len(v)>200 and len(v.split())>35]
  encoded=(json.dumps(ps,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode();assert sha(encoded)==book['body']['sha256']
  if not body.exists():write(body,ps)
  assert pin(body)==book['body'];restored.append(book['id'])
 for r in read(R/'PINS1253.json')['pins']:
  p=ROOT/r['local']['path'];b=subprocess.check_output(['git','show',r['commit']+':'+r['original']]);assert sha(b)==r['local']['sha256']
  if not p.exists():p.write_bytes(b)
  assert pin(p)==r['local']
 checks=[]
 for job in read(R/'INPUTS_B_s2_pilot.json')['jobs']:
  p,a=plant(job['language'],job['seed'],job['s'])
  for kind,value in [('input',dict(packet=p,B=a['key']['B'])),('answer',a)]:
   b=(json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode();assert sha(b)==job[kind]['sha256']and len(b)==job[kind]['bytes']
  checks.append(dict(tag=job['tag'],input_hash=True,answer_hash=True))
 result=dict(utc=utc(),sources=restored,checks=checks,search_calls=0,answer_files_read=0)
 dump('REPRODUCTION1253',result);print(json.dumps(result))

if __name__=='__main__':main()
