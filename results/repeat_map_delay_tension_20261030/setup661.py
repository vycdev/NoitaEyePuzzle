import pathlib,shutil,json,hashlib,subprocess,datetime
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];S=ROOT/'results/r63_held_out_card_20261030'
def pin(p):return {'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
files=[p for p in (S/'reused611').rglob('*') if p.is_file() and '__pycache__' not in str(p)]
files += [S/x for x in ('worker621.cjs','reducers644.py','study644.py','validate644.py')]
receipts=[]
for p in files:
 old=subprocess.run(['git','show','5e91fa8c:'+str(p.relative_to(ROOT))],capture_output=True,check=True).stdout
 assert old==p.read_bytes(),p
 receipts.append(pin(p))
shutil.copytree(S/'reused611',D/'reused611',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
for name in ('reducers644.py',):shutil.copy2(S/name,D/name)
shutil.copytree(S/'generated/public',D/'generated/public',dirs_exist_ok=True)
(D/'START.json').write_text(json.dumps({'utc':'2026-10-30T10:35:58Z','cap_seconds':10800,'delivery_reserve_seconds':1500,'step':661,'worker_threads':1,'owned_paths':[str(D.relative_to(ROOT)),'notes/REPEAT_MAP_DELAY_TENSION_20261030.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','README.md','research-map.html','data/research-map.json'],'Eye_access':'One deterministic c0-excluded recount after graph controls; no fit; no fresh target claim. All previously published structure including 363/111/252 exposed.','forbidden_steps':[613,646,647,650,651,652,653,654,656,658,'above658 except own661 administrative pending fold only']},indent=2)+'\n')
manifest=json.loads((S/'GENERATED_MANIFEST.json').read_text());entries={r['path']:r for r in manifest['files']};bulk=[]
for name in ('packets.jsonl','rows.jsonl','jobs.json'):
 p=S/'generated/main'/name;q=pin(p);assert q==entries[q['path']],(q,entries.get(q['path']));bulk.append(q)
(D/'AUTHENTICATION.json').write_text(json.dumps({'commit':'5e91fa8c','files':receipts,'saved644':bulk,'public_copied_no_change':True},indent=2)+'\n')
# Inherited module paths/clocks are read only. Production uses own utilities.
s=(S/'worker621.cjs').read_text().replace('outside644','outside661').replace('[644000000,','[661000000,')
s=s.replace("function packet(q,b,core)","function packet(q,b,core)")
s=s.replace("module.exports={key,canonical,packet,base,run,M,F,rand,same}","module.exports={key,canonical,packet,base,run,M,F,rand,same}")
(D/'worker661.cjs').write_text(s)
(D/'detector661.cjs').write_text("const fs=require('fs');const C=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/detector.cjs');let text='';process.stdin.on('data',s=>text+=s);process.stdin.on('end',()=>process.stdout.write(JSON.stringify(JSON.parse(text).map(S=>C.detect(S).H))));\n")
print('authenticated',len(files),'code/config files and',len(bulk),'main files')
