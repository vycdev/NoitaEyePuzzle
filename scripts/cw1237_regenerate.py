"""Restore exact frozen public source bodies and replay synthetic inputs only.

No Eye packet is read or solved. Existing source files are never overwritten.
HTML wrapper bytes may change at the public publisher; normalized source body
hashes must match exactly. Failed body matches are explicit external drift.
"""
from cw1237_common import *
import html,urllib.request
from html.parser import HTMLParser

def restore():
 setup();from cw1237_stage0 import ParagraphText
 rows=[]
 for b in read(R/'SOURCES1237.json')['books']:
  body=ROOT/b['body']['path'];rawpath=ROOT/b['raw']['path']
  if body.exists():assert pin(body)==b['body'];rows.append(dict(book=b['book'],body_match=True,existing=True));continue
  if rawpath.exists():raw=rawpath.read_bytes()
  else:raw=urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (Noita public puzzle corpus replay)'}),timeout=40).read()
  text=raw.decode('utf-8-sig')
  if type(b['book'])==int:
   a=re.search(r'\*\*\* START OF .*?\*\*\*',text);z=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and z;source=text[a.end():z.start()]
  else:
   parser=ParagraphText();parser.feed(text);source=html.unescape(''.join(parser.out))
  encoded=source.encode();assert sha(encoded)==b['body']['sha256']and len(encoded)==b['body']['bytes'],('PUBLIC_SOURCE_BODY_DRIFT',b['book'])
  body.parent.mkdir(parents=True,exist_ok=True);body.write_bytes(encoded)
  if not rawpath.exists():rawpath.write_bytes(raw)
  rows.append(dict(book=b['book'],body_match=True,raw_match=sha(raw)==b['raw']['sha256'],existing=False))
 write(G/'source_replay_receipt.json',dict(utc=utc(),rows=rows));print(json.dumps(dict(source_bodies=len(rows),all_exact=True)))

def plants():
 from cw1237_sources import natural_packet,segment_shuffle
 from cw1237_transport import draw,encode
 f=read(R/'PILOT_FREEZE1237.json');host=f['host'];out=[]
 for which,seeds,langs,base in [('sanity',[f['sanity']['seed']],['EN'],612371000000),('pilot',f['stage2']['seeds'],f['stage2']['languages'],612371001000)]:
  entries=[]
  for i,(seed,lang)in enumerate(zip(seeds,langs)):
   pt,prov=natural_packet(lang,base+i);opening=[''.join(ABC[a]for a in row[:12])for row in pt];key,sigma=draw(seed,host);ct=encode(host,key,sigma,pt)
   if which=='sanity':decoy=opening.copy();s=list(decoy[3]);s[11]=ABC[(ABC.index(s[11])+1)%27];decoy[3]=''.join(s)
   else:decoy,_=segment_shuffle(opening,612372000000+i)
   for kind,ss in [('true',opening),('decoy',decoy)]:entries.append(dict(id=f'{which}_{kind}_{i}',kind=kind,plant=i,language=lang,ct=ct,opening=ss))
  dst=G/f'replayed/{which}_entries.json';write(dst,entries);expected=read(R/(which.upper()+'_INPUT_SEAL1237.json'))['inputs'];assert pin(dst)['sha256']==expected['sha256'];out.append(dict(which=which,input_hash_exact=True,regenerated=pin(dst),frozen=expected))
 write(G/'synthetic_input_replay_receipt.json',dict(utc=utc(),rows=out,no_Eye_access=True));print(json.dumps(out))
if __name__=='__main__':
 restore()
 if '--rebuild-pilot-inputs'in sys.argv:plants()
