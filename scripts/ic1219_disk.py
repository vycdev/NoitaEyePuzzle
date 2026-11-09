"""Manifest-first deletion of unreferenced old ignored bulk in this clone only."""
from ic1219_common import *
NAMES=['marathon106_1204_20261108','skelr_1205_20261108','basepre_1206_20261108','skelr2_1207_20261108','skelr3_1208_20261108','pfxsplit_1209_20261108','m1red_1210_20261108','marathon107_1211_20261108','carrygate_1212_20261108','chartsplit_1213_20261109','rootcore_1214_20261109','jobcontrast_1215_20261109','marathon108_1216_20261109','atlascarry_1217_20261109','cribjob_1218_20261109']
def manifest():
 clock('stage0_disk_manifest');before=shutil.disk_usage(ROOT).free
 tracked=subprocess.check_output(['git','ls-files','--',*['results/'+n for n in NAMES],'scripts','notes'],text=True).splitlines()
 prefixes=('sk1208_','pfx1209_','m1r1210_','m107_1211_','cg1212_','cs1213_','rc1214_','jc1215_','m108_1216_','ac1217_','cj1218_')
 notes=['MARATHON106_20261108.md','SKELR_20261108.md','BASEPRE_20261108.md','SKELR2_20261108.md','SKELR3_20261108.md','PFXSPLIT_20261108.md','M1RED_20261108.md','MARATHON107_20261108.md','CARRYGATE_20261108.md','CHARTSPLIT_20261109.md','ROOTCORE_20261109.md','JOBCONTRAST_20261109.md','MARATHON108_20261109.md','ATLASCARRY_20261109.md','CRIBJOB_20261109.md']
 paths=[ROOT/p for p in tracked if p.startswith('results/') or (p.startswith('scripts/') and Path(p).name.startswith(prefixes)) or Path(p).name in notes]
 paths += [Path('/Users/vycdev/eyeloop/prompts')/f'iter{n}_task.md' for n in (1216,1218)]
 texts=[(str(p),p.read_text(errors='replace')) for p in paths if p.suffix in ('.json','.jsonl','.md','.py','.cpp','.h','.txt')]
 protected={'sk1205','sk1208','cg1212','rc1214','ac1217','ic1219'};delete=[];keep=[]
 for p in sorted((ROOT/'generated').iterdir()):
  m=re.search(r'(\d{4})$',p.name);step=int(m[1]) if m else None
  refs=[n for n,t in texts if p.name in t]
  if p.name in protected or step is None or step>1207 or refs:keep.append(dict(path=str(p.relative_to(ROOT)),references=refs,protected=p.name in protected));continue
  tracked_here=subprocess.check_output(['git','ls-files','--',str(p.relative_to(ROOT))],text=True).strip()
  if tracked_here:keep.append(dict(path=str(p.relative_to(ROOT)),references=[],reason='Contains tracked preservation file'));continue
  ignored=subprocess.run(['git','check-ignore','-q',str(p.relative_to(ROOT))]).returncode==0
  if not ignored:
   children=list(p.iterdir());ignored=all(subprocess.run(['git','check-ignore','-q',str(q.relative_to(ROOT))]).returncode==0 for q in children)
  if not ignored:keep.append(dict(path=str(p.relative_to(ROOT)),references=[],reason='Not wholly ignored'));continue
  kb=int(subprocess.check_output(['du','-sk',str(p)],text=True).split()[0]);files=sum(1 for q in p.rglob('*') if q.is_file())
  delete.append(dict(path=str(p.relative_to(ROOT)),allocated_KiB=kb,files=files,producer_step=step,why_safe='Ignored reproducible bulk produced at/before1207; no name/path reference in exact allowlisted1208-1218 receipts, pins, scripts, notes or iter1216/1218 task; no tracked files. Historical tracked artifacts preserved.'))
 dump('DISK1219_MANIFEST',dict(utc=utc(),free_before_bytes=before,proposed=delete,total_allocated_KiB=sum(x['allocated_KiB'] for x in delete),kept=keep,audit_files=[pin(p) for p in paths if p.exists()],deletion_scope='Only listed ignored folders under THIS clone generated/',status='FROZEN_BEFORE_DELETE'))
 checkpoint('stage0 disk deletion manifest before deletion')
def delete():
 m=read(R/'DISK1219_MANIFEST.json');remote=subprocess.check_output(['git','show','origin/main:results/isocopy_1219_20261109/DISK1219_MANIFEST.json']);assert remote==(R/'DISK1219_MANIFEST.json').read_bytes()
 rows=[]
 for x in m['proposed']:
  p=ROOT/x['path'];assert p.parent==ROOT/'generated' and p.name not in ('sk1205','sk1208','cg1212','rc1214','ac1217','ic1219');shutil.rmtree(p);rows.append(x['path'])
 free=shutil.disk_usage(ROOT).free;external=[]
 if free<15*1024**3:
  folders=list(ROOT.parent.glob('NoitaEyePuzzle-longjob-*'))+[p/'generated' for p in ROOT.parent.glob('NoitaEyePuzzle-lane*') if (p/'generated').exists()]
  for p in folders:external.append(dict(path=str(p),allocated_KiB=int(subprocess.check_output(['du','-sk',str(p)],text=True).split()[0]),read_only=True))
 dump('DISK1219',dict(utc=utc(),deleted=rows,free_before_bytes=m['free_before_bytes'],free_after_bytes=free,net_freed_bytes=free-m['free_before_bytes'],target_15GiB=free>=15*1024**3,other_clone_sizes_read_only=external))
 print('DISK',free/1024**3,'GiB',len(rows),'folders deleted',flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()

def reclaim_manifest():
 clock('stage0_individual_reclaim');m=read(R/'DISK1219_MANIFEST.json');audit=m['audit_files'];consumers=[];hard=[]
 for x in audit:
  p=Path(x['path']);p=p if p.is_absolute() else ROOT/p
  if not p.exists():continue
  txt=p.read_text(errors='replace')
  # Historical disk listings document existence, not an input dependency.
  if 'DISK' in p.name.upper() or p.name in ('SKELR2_20261108.md',):continue
  consumers.append((str(p),txt))
  if 'PINS' in p.name or p.parent==Path('/Users/vycdev/eyeloop/prompts'):hard.append((str(p),txt))
 selected=[];kept=[]
 for folder in ['bf1080/outputs','cb1129/runs','cn1139/runs','ph1102/outputs','m87_1091/outputs','cf1132/runs','ct1195/outputs']:
  p=ROOT/'generated'/folder
  if not p.exists():continue
  producer=int(re.search(r'(\d{4})/',folder)[1]);assert producer<=1207
  for q in p.rglob('*'):
   if not q.is_file() or q.is_symlink() or q.stat().st_size<8*1024**2:continue
   rel=str(q.relative_to(ROOT))
   # Preserve every exact filename and any directory explicitly consumed by a
   # recent pin/task. Also preserve historical actual-puzzle outputs by name.
   refs=[name for name,t in consumers if rel in t or q.name in t]
   ancestors=[str(z.relative_to(ROOT)) for z in q.parents if z.is_relative_to(ROOT/'generated') and z!=ROOT/'generated']
   refs += [name for name,t in hard if any(a in t for a in ancestors)]
   if refs or any(w in rel.lower() for w in ('eye','actual','parent','truth','answer')):kept.append(dict(path=rel,references=sorted(set(refs)),historical_actual_name=any(w in rel.lower() for w in ('eye','actual','parent','truth','answer'))));continue
   if subprocess.check_output(['git','ls-files','--',rel],text=True).strip():continue
   assert subprocess.run(['git','check-ignore','-q',rel]).returncode==0
   st=q.stat();selected.append(dict(path=rel,bytes=st.st_size,allocated_bytes=st.st_blocks*512,mtime_ns=st.st_mtime_ns,producer_step=producer,why_safe='Ignored synthetic per-call output, old producer<=1207; no exact path/name consumer in1208-1218 receipts/scripts/notes; no ancestor referenced by pins1212-1217 or task1216/1218; old disk inventories are existence listings only. Contents neither read nor hashed.'))
 m.update(individual_reclaim=selected,individual_kept=kept,reclaim_allocated_bytes=sum(x['allocated_bytes'] for x in selected),reclaim_utc=utc(),reclaim_status='FROZEN_BEFORE_DELETE');dump('DISK1219_MANIFEST',m);print('RECLAIM_MANIFEST',len(selected),m['reclaim_allocated_bytes']/1024**3,flush=True);checkpoint('stage0 individual synthetic bulk deletion manifest')
def reclaim_delete():
 m=read(R/'DISK1219_MANIFEST.json');assert subprocess.check_output(['git','show','origin/main:results/isocopy_1219_20261109/DISK1219_MANIFEST.json'])==(R/'DISK1219_MANIFEST.json').read_bytes();before=shutil.disk_usage(ROOT).free
 for x in m['individual_reclaim']:
  p=ROOT/x['path'];assert p.is_relative_to(ROOT/'generated');st=p.stat();assert(st.st_size,st.st_mtime_ns)==(x['bytes'],x['mtime_ns']);p.unlink()
 old=read(R/'DISK1219.json') if (R/'DISK1219.json').exists() else {};old.update(reclaim_before_bytes=before,individual_deleted=len(m['individual_reclaim']),reclaim_free_after_bytes=shutil.disk_usage(ROOT).free,reclaim_deleted_allocated_bytes=m['reclaim_allocated_bytes'],utc=utc());old['target_15GiB']=old['reclaim_free_after_bytes']>=15*1024**3;dump('DISK1219',old);print('RECLAIM_FREE',old['reclaim_free_after_bytes']/1024**3,flush=True)
