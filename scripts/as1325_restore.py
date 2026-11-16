"""Restore pinned public sources/plants and replay selected synthetic outputs.

No source reselection, search, clock reset, Eye input or private fixture access.
Use the task-local Python/PYTHONPATH described in BULK_MANIFEST.json.
"""
from as1325_run import *
import urllib.request

def run():
 for b in read(R/'RESERVATIONS_pilot.json')['books']:
  raw=ROOT/b['raw']['path']
  if not raw.exists():
   req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
   raw.write_bytes(urllib.request.urlopen(req,timeout=30).read())
  assert pin(raw)==b['raw'];h=raw.read_text(encoding='utf-8-sig')
  ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
  body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n';bp=ROOT/b['body']['path'];bp.write_text(body);assert pin(bp)==b['body']
 books=read(R/'RESERVATIONS_pilot.json')['books'];plants=read(R/'PLANTS_pilot.json')['plants']
 for li,law in enumerate(('W8','free')):
  for lang in ('en','fi'):
   tag='pilot_'+law+'_'+lang;seed=1325101+10*li+(lang=='fi');b=next(b for b in books if b['language']==lang and b['index']==li)
   pt,draws=source((ROOT/b['body']['path']).read_text(),seed);key,tries=broadkey(seed+10**13,law)
   p=dict(n=29,a=27,readers=readers(29),ciphertext=encrypt(pt,key,29),crib=pt,language=lang)
   a=dict(key=key,plaintext=pt,seed=seed,law=law,book=b['id'],draw_offsets=draws,rejection_attempts=tries)
   ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');write(ip,p);write(ap,a);ref=next(r for r in plants if r['tag']==tag)
   assert pin(ip)==ref['input']and pin(ap)==ref['answer']
   p['answer_tag']=tag;write(G/'inputs'/('whole_'+law+'_'+lang+'.json'),p)
 f=R/'SELECTED_WITNESSES.json'
 if f.exists():
  for w in read(f)['outputs']:
   p=read(G/'inputs'/(w['tag']+'.json'));o=w['selected_without_text'];o['plaintext']=p['crib'];o['warm']['plaintext']=p['crib']
   op=G/'outputs'/(w['tag']+'.json');write(op,o);assert pin(op)==w['output']
   assert certificate(p,o['key'],o['plaintext'],o['law'])==w['certificate']
 print('PINNED_SOURCES_PLANTS_AND_SELECTED_OUTPUTS_REPLAYED',flush=True)

if __name__=='__main__':run()
