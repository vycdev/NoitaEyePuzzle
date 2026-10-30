import sys
sys.dont_write_bytecode=True
import pathlib,json,hashlib,shutil,subprocess,datetime
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=ROOT/'results/marathon37_20261030'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(P/n).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def pin(p):return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
save('START.json',dict(utc='2026-10-30T19:46:50+00:00',deadline='2026-10-30T23:46:50+00:00',research_stop='2026-10-30T23:21:50+00:00',max_workers=2,python='/Users/vycdev/eyeloop/venv/bin/python',namespace=745000000,clock='UTC elapsed conservatively charged as awake; owner says Mac never sleeps'))
auth=json.loads((OLD/'AUTHENTICATION.json').read_text());records=[]
for r in auth['files']:
 src=ROOT/r['path']
 if src.is_relative_to(OLD) and ('generated/closure/' in r['path'] or 'generated/public/' in r['path'] or 'pinned735/' in r['path']):
  assert src.stat().st_size==r['bytes'] and sha(src)==r['sha256'];dst=P/src.relative_to(OLD);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);records.append(pin(dst))
 elif src.suffix=='.py':
  assert sha(src)==r['sha256'],src;records.append(pin(src))
for name in ('source743.cjs','machine740.cjs','common743.py','study743.py'):
 src=OLD/name;dst=P/name;shutil.copyfile(src,dst);assert sha(dst)==sha(src);records.append(pin(dst))
for name in ('notes/MARATHON37_20261030.md','notes/REPEAT_MAP_DELAY_TENSION_20261030.md','results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_reader_cover_20261030/EYE_GAPS.json'):
 records.append(pin(ROOT/name))
# Fold exactly the handoffs present on origin at initial fold, not other running-step files.
subprocess.run(['git','fetch','origin','main'],cwd=ROOT,check=True)
origin=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],cwd=ROOT,text=True).splitlines();fold=[]
for name in names:
 if not name.endswith('_IDEAS_ROWS.md'):continue
 blob=subprocess.check_output(['git','show','origin/main:'+name],cwd=ROOT);p=ROOT/name
 if p.exists():assert p.read_bytes()==blob
 with (ROOT/'notes/IDEAS.md').open('ab') as f:f.write(b'\n\n<!-- step745 initial administrative fold: '+name.encode()+b' -->\n\n'+blob+b'\n')
 if p.exists():p.unlink()
 fold.append(dict(path=name,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()))
save('LEDGER_FOLD.json',dict(origin=origin,folded=fold,scientific_use='Pending rows only; no742/744 notes/results'))
save('AUTHENTICATION.json',dict(status='PASS',files=records,excluded=['raw Eye','scratch','step742/744 notes/results'],unchanged_copied=['source743.cjs','machine740.cjs','common743.py','study743.py']))
save('REPAIRS.json',dict(preblock_no_value=[],postblock_no_value=[],wrong_value_logic=[],formatting=[]))
print(json.dumps(dict(pins=len(records),folded=len(fold))))
