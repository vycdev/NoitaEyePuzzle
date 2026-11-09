"""Origin-wide metadata audit; sealed input pins; fresh source roles before plants."""
from cs1213_common import *
def main():
 clock('stage0');free=disk('initial');worker_policy('stage0')
 commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines()
 paths=[p for p in paths if p.startswith('results/')and p.endswith('.json')and any(t in Path(p).name.upper()for t in ('RESERVATION','SOURCES'))]
 nums=set();strings=set();meta=[];raws=[]
 def visit(x,field=''):
  if isinstance(x,dict):
   for k,v in x.items():visit(v,k)
  elif isinstance(x,list):
   for v in x:visit(v,field)
  elif type(x)==int and 0<x<100000 and any(t in field.lower()for t in('book','spare','ids','union','reserved')):nums.add(x)
  elif isinstance(x,str):
   strings.add(x)
   for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
 for p in paths:
  raw=subprocess.check_output(['git','show',commit+':'+p]);visit(json.loads(raw));raws.append(raw.decode());meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 write(G/'reservation_audit.json',dict(numeric_union=sorted(nums),strings=sorted(strings),files=meta));(G/'reservation_metadata.txt').write_text('\n'.join(raws))
 selected=[];roles=['pilot','gate','gate','calibration','spare','panel','panel']
 ids=[b for b in range(35000,35200)if b not in nums][:40]
 for b,role in zip(ids,roles):selected.append(dict(book=b,language='EN',role=role,url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'))
 for year,role in zip(range(1881,1888),roles):
  work=f'valvoja/{year}';assert not any(work in x.lower()for x in strings),work
  selected.append(dict(book='RB:'+work,language='FI',role=role,url='https://runeberg.org/'+work+'/'))
 pins=[ROOT/'scripts'/n for n in ('pfx1209_solver.cpp','pfx1209_frozen.h','pfx1209_afhost.cpp','m107_1211_core.cpp','m107_1211_corelib.h','m107_1211_solver.cpp')]
 for folder,ns in [('pfxsplit_1209_20261108',['SOUNDNESS1209.md','PINS1209.json']),('marathon107_1211_20261108',['CORE1211.json','SUFFIX_EXCLUSION1211.md','SUFFIX_EXCLUSION1211.json','FREEZE1211.json','PINS1211.json'])]:pins.extend(ROOT/'results'/folder/n for n in ns)
 old=ROOT/'results/pfxsplit_1209_20261108'
 names=['Eye_PFXWORD7']+[f'Eye_{d}_parent{i}'for d in ('PFXWORD7','PFXCOUNT7')for i in range(4)]
 for n in names:
  seal=read(old/f'SEAL_{n}.json')
  for field in ('input','output'):
   assert pin(ROOT/seal[field]['path'])==seal[field];pins.append(ROOT/seal[field]['path'])
  pins.append(old/f'SEAL_{n}.json')
 checked={str(n):[x['path']for x in meta if str(n)in x['path'] and any(t in Path(x['path']).name.upper()for t in ('RESERVATION','SOURCES'))]for n in(1206,1208,1210,1211,1212)}
 assert all(checked.values()),checked
 dump('PINS1213',dict(utc=utc(),start_utc=START.isoformat(),origin_commit=commit,pins=[pin(p)for p in pins],owned_paths=['scripts/cs1213_*','results/chartsplit_1213_20261109/','generated/cs1213/','notes/CHARTSPLIT_20261109.md','notes/pending/step1213_IDEAS_ROWS.md'],stage1_only='Necessary relaxations on already exposed sealed Eye+8parents; no DFA, plaintext/key fitting or decode. Eye exposure is design selection, never held-out.',input_order='E1/W1/E2/W2/E3/W3/E4/W4/E5'))
 dump('DISK1213',dict(utc=utc(),initial_free_bytes=free,freed_bytes=0,deletions=0,decision='Above12GiB; no cleanup authorized or necessary.',launch_floor_bytes=5*1024**3,stop_floor_bytes=3*1024**3,monitor_seconds=30))
 dump('RESERVATIONS1213',dict(utc=utc(),origin_commit=commit,metadata=meta,metadata_count=len(meta),numeric_union_count=len(nums),required_steps=checked,selected=selected,EN_replacement_candidates=ids[7:],provisional=True,no_plants=True,seeds=dict(host=1213000000,admission=1213200000,contrast=1213300000,pilot=1213400000,gate=1213500000)))
 (ROOT/'notes/CHARTSPLIT_20261109.md').write_text('# CHARTSPLIT — step1213, lane2\n\nStart UTC:2026-11-09T01:15:37Z. Four-hour measured awake cap; UTC elapsed on owner-declared never-sleeping Mac. Stage0 audits origin reservations including1206/1208/1210/1211/1212 and reserves disjoint EN/FI roles before any plant. Disk exceeds12GiB; no deletions. Stage1 accesses only necessary relaxations of the exposed sealed Eye and8parents. This is disclosed design-selection exposure, not a decode.\n')
 checkpoint('stage0 pins disk full origin reservation audit and fresh roles before plants')
if __name__=='__main__':main()
