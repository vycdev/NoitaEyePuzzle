"""Exact metadata-only origin reservation audit, including inherited unions."""
from m107_1211_common import *
def main():
 clock('stage0');disk('stage0');worker_policy('stage0')
 commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines()
 names=[p for p in names if p.startswith('results/')and p.endswith('.json')and Path(p).name.upper().startswith(('RESERVATION','SOURCES'))];union=set();strings=set();meta=[];raws=[]
 def visit(v,field=''):
  if isinstance(v,dict):
   for k,x in v.items():visit(x,k)
  elif isinstance(v,list):
   for x in v:visit(x,field)
  elif type(v)==int and 0<=v<100000 and any(t in field.lower()for t in('book','spare','ids')):union.add(v)
  elif isinstance(v,str):strings.add(v)
 for p in names:
  raw=subprocess.check_output(['git','show',commit+':'+p]);visit(json.loads(raw));raws.append(raw.decode());meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 write(G/'reservation_audit.json',dict(numeric_union=sorted(union),strings=sorted(strings),files=meta));(G/'reservation_metadata.txt').write_text('\n'.join(raws))
 selected=[]
 for lang,ids in [('EN',[30004,30008,30009,30010,30013,30014,30015,30016,30018,30019,30020,30021,30024,30026,30027,30029])]:
  free=[b for b in ids if b not in union];assert len(free)>=7
  for b,r in zip(free[:7],['pilot','gate','gate','calibration','spare','panel','panel']):selected.append(dict(book=b,role=r,language=lang,url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'))
 # Runeberg works are reserved now; title/provider cross-check precedes use.
 fi=['aura','kymi','taiteenhi','suurirusu','sejaekm','skpikakuvi','uudempi','vuosisata','opaskorkea','kanootissa','hnmatkani']
 free=[b for b in fi if not any(b in s.lower()for s in strings)];assert len(free)>=7
 for b,r in zip(free[:7],['pilot','gate','gate','calibration','spare','panel','panel']):selected.append(dict(book='RB:'+b,role=r,language='FI',url='https://runeberg.org/'+b+'/'))
 old=ROOT/'results/pfxsplit_1209_20261108';files=[ROOT/'scripts'/('pfx1209_'+n)for n in('solver.cpp','frozen.h','afhost.cpp','engine.py','models.py')]+[old/n for n in('SOUNDNESS1209.md','DERIVED_SWEEPS1209.json','RESERVATIONS1209.json','PINS1209.json')]+[ROOT/'results/marathon106_1204_20261108/RESERVATIONS1204_V2.json']
 sealnames=['Eye_PFXWORD7','Eye_PFXCOUNT7']+[f'Eye_{d}_parent{i}'for d in('PFXWORD7','PFXCOUNT7')for i in range(4)]
 for n in sealnames:
  s=read(old/f'SEAL_{n}.json')
  for v in ('input','output'):
   assert pin(ROOT/s[v]['path'])==s[v];files.append(ROOT/s[v]['path'])
  files.append(old/f'SEAL_{n}.json')
 dump('PINS1211',dict(utc=utc(),start_utc=START.isoformat(),origin_commit=commit,pins=[pin(p)for p in files],sealed_exposed_packets_only=True,stage1_access='Only frozen necessary filter, no DFA or key/plaintext fitting',prior_exposure='All nine public Eye messages and previous exact UNSAT verdicts already exposed.'))
 dump('RESERVATIONS1211',dict(utc=utc(),origin_commit=commit,metadata=meta,metadata_count=len(meta),numeric_union_count=len(union),audit_bulk=pin(G/'reservation_audit.json'),selected=selected,provisional_FI_urls=True,requires_title_provider_and_download_validation_before_use=True,steps1206_1208_1210_checked=all(any(f'_{n}_'in x['path']for x in meta)for n in(1206,1208,1210)),seeds=dict(host=[1211000000,1211009999],random_laws=[1211010000,1211019999],contrast=[1211020000,1211029999],admission=[1211200000,1211299999],pilot=[1211400000,1211409999],gate=[1211500000,1211509999]),plants_exist=False))
 assert read(R/'RESERVATIONS1211.json')['steps1206_1208_1210_checked']
 (ROOT/'notes/MARATHON107_20261108.md').write_text('# MARATHON107 — step1211, lane2\n\nStart: 2026-11-08T22:41:17Z. Four-hour measured-awake cap; UTC elapsed on the owner-declared never-sleeping Mac. Stage0 pins engine P, the already exposed sealed Eye and eight parents, and performs the complete origin reservation metadata audit including inherited numeric unions and steps1206/1208/1210. New source reservations precede plants; provisional Finnish work URLs must validate before use. No target fitting is authorized in Stage1.\n')
 clock('stage0_complete');checkpoint('stage0 pins and full origin reservations before plants')
if __name__=='__main__':main()
