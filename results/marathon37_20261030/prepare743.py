"""Exact-path input authentication and administrative ledger fold; no experiment."""
import sys
sys.dont_write_bytecode=True
import pathlib,json,hashlib,shutil,datetime,subprocess
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parents[1]; OLD=ROOT/'results/sparse_reader_dose_20261030'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(ROOT)),'sha256':sha(p),'bytes':p.stat().st_size}
def save(n,x): (P/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
P.mkdir(exist_ok=True); (P/'generated').mkdir(exist_ok=True)
for n in ('tmp','cache'): (P/'generated'/n).mkdir(exist_ok=True)
save('START.json',{'utc':'2026-10-30T18:26:01+00:00','deadline':'2026-10-30T22:26:01+00:00','research_stop':'2026-10-30T22:01:01+00:00','clock':'UTC elapsed conservatively charged as awake on owner-described never-sleeping Mac','max_workers':2,'python':'/Users/vycdev/eyeloop/venv/bin/python','namespace':743000000})
auth=json.loads((OLD/'AUTHENTICATION.json').read_text()); records=[]
for r in auth['closure_and_public_files']:
 src=OLD/r['path']; assert src.stat().st_size==r['bytes'] and sha(src)==r['sha256'],str(src)
 dst=P/r['path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);records.append(pin(dst))
for r in auth['reused735_pins']:
 src=OLD/'pinned735'/pathlib.Path(r['path']).name
 assert sha(src)==r['sha256'];dst=P/'pinned735'/src.name;dst.parent.mkdir(exist_ok=True);shutil.copyfile(src,dst);records.append(pin(dst))
shutil.copyfile(OLD/'worker740.cjs',P/'machine740.cjs');records.append(pin(P/'machine740.cjs'))
for r in json.loads((OLD/'PYTHON_MODULE_AUTHENTICATION.json').read_text())['files']:
 src=pathlib.Path(r['path']);assert sha(src)==r['sha256'],str(src);records.append(pin(src))
notes=['SPARSE_READER_DOSE_20261030.md','MARATHON36_20261030.md','MARATHON21_SOURCE_LAW_13RUN_20261029.md','KIN_PAIR_SOURCE_LAW_20261030.md','KIN_UNITED_WORD_DONOR_TRADEOFF_20261030.md','REPEAT_MAP_DELAY_TENSION_20261030.md','REPEAT_MAP_REPAIR_FRONTIER_20261030.md','FORCED_REPEAT_MENU_POWER_SCREEN_20261030.md','COPY_GRAPH_SOURCE_TRANSFER_20261029.md']
records += [pin(ROOT/'notes'/n) for n in notes]
records += [pin(ROOT/'notes/IDEAS.md'),pin(ROOT/'data/research-map.json'),pin(ROOT/'AGENTS.md'),pin(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')]
save('AUTHENTICATION.json',{'status':'PASS','files':records,'copy_policy':'740 authenticated closure, public books and four pinned735 files copied byte for byte; unchanged740 machine; Python scoring imports authenticated at original exact paths','excluded':['running741/742 notes/results','raw Eye data','scratch and private fixture'],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
# Only handoffs present at the initial origin fold are eligible scientific context.
pending=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],cwd=ROOT,text=True).splitlines();fold=[]
for name in pending:
 if not name.endswith('_IDEAS_ROWS.md'):continue
 p=ROOT/name;assert p.is_file();blob=subprocess.check_output(['git','show','origin/main:'+name],cwd=ROOT);assert p.read_bytes()==blob
 with (ROOT/'notes/IDEAS.md').open('ab') as f:f.write(b'\n\n<!-- step743 initial administrative fold: '+name.encode()+b' sha256:'+hashlib.sha256(blob).hexdigest().encode()+b' -->\n\n'+blob+b'\n')
 fold.append(pin(p));p.unlink()
save('LEDGER_FOLD.json',{'origin':subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip(),'folded':fold,'status':'PASS','later_handoffs':'Delivery-only administrative fold after scientific seal; no research input.'})
print(json.dumps({'authenticated':len(records),'folded':len(fold)}))
