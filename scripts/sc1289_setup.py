"""Rebuild exact puzzle pins without retained answer access."""
from sc1289_common import *
import html,urllib.request
def body_bytes(b):
 src=ROOT/'generated/sc1289/books'/Path(b['body']['path']).name
 if src.exists():
  data=src.read_bytes();assert sha(data)==b['body']['sha256'];return data
 for base in [ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle')]+[Path('/Users/vycdev/code/NoitaEyePuzzle-lane'+str(i)) for i in range(2,16)]:
  src=base/b['body']['path']
  if src.exists():
   data=src.read_bytes();assert sha(data)==b['body']['sha256'];return data
 raw=urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'NoitaEyePuzzle public prose replay'}),timeout=25).read()
 (G/'books'/Path(b['raw']['path']).name).write_bytes(raw);text=raw.decode('utf-8-sig')
 if b['language']=='EN':
  lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert lo and hi
  ps=[v for v in re.split(r'\n\s*\n',text[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35]
 else:
  ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',text,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
 result=(json.dumps(ps,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode();assert sha(result)==b['body']['sha256'],'PUBLIC_BODY_CHANGED';return result
def main():
 clock('stage0_rebuild',True);files=[]
 old=read(ROOT/'results/tchybrid_1284_20261110/PINS.json')
 for row in old['files']:
  b=blob(row['source'],row['commit']);assert sha(b)==row['snapshot']['sha256']
  dest=G/'frozen'/Path(row['source']).name;dest.write_bytes(b)
  files.append(dict(source=row['source'],commit=row['commit'],snapshot=pin(dest)))
 dump('PINS',dict(exact_commit='7d913182f',harness_commit='9c1d33cd6',files=files))
 write(R/'PINS1266.json',read(ROOT/'results/tchybrid_1284_20261110/PINS1266.json'))
 cat=read(ROOT/'results/tchybrid_1284_20261110/SOURCES1266.json')
 for b in cat['books']:
  dest=G/'books'/Path(b['body']['path']).name;dest.write_bytes(body_bytes(b));b['body']=pin(dest)
 dump('SOURCES1266',cat)
 h=modules();cases=read(ROOT/'results/tchybrid_1284_20261110/INPUTS.json')['cases']
 for c in cases:
  src=ROOT/c['input']['path'];dest=G/'inputs'/(c['tag']+'.json')
  if src.exists():assert pin(src)==c['input'];shutil.copyfile(src,dest)
  else:
   p,_=h.plant(c['language'],c['seed'],26,3600,'T',c['role']);write(dest,p);assert pin(dest)['sha256']==c['input']['sha256']
  c['input']=pin(dest)
 dump('INPUTS',dict(cases=cases,retained_answers_read=False))
 h=modules()
 for c in cases:
  p=read(ROOT/c['input']['path']);regen,a=h.plant(c['language'],c['seed'],26,600,'T',c['role']);assert dict(p,cap=600)==regen
  # Locally regenerated oracle names are permitted diagnostic inputs. No
  # retained answer file is read; answers stay out of the solver packet.
  for m in (0,20,40,62,83):
   write(G/'inputs'/(c['language']+str(m)+'.json'),dict(regen,fixed_names={str(g):a['q'][g] for g in early(p)[:m]}))
 qp,unused=h.plant('FI',1266000010081,8,600,'T','pilot');write(G/'inputs/qual8_FI.json',qp)
 dump('PROTOCOL',dict(start=START,hard_seconds=12600,stage_caps_minutes=[30,75,60,20],pins=['7d913182f','9c1d33cd6'],synthetic_only=True,eye_access=False,workers=2,oracle_names_regenerated=True,retained_answers_read=False))
 harness=[]
 for name in ('common','run','solver','audit','setup'):
  path='scripts/th1284_'+name+'.py';dest=G/'frozen'/Path(path).name;dest.write_bytes(blob(path,'9c1d33cd6'));harness.append(dict(source=path,commit='9c1d33cd6',snapshot=pin(dest)))
 dump('HARNESS_PINS',dict(files=harness,per_case_monotonic_reset_in_owned_roundtrips=True))
 checkpoint('REBUILD',plant_inputs=2);print('REBUILT',flush=True)
if __name__=='__main__':main()
