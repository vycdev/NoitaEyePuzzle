import os,pathlib,shutil,json,hashlib,subprocess,datetime
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; S=ROOT/'results/repeat_map_delay_tension_20261030'
def pin(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=h.hexdigest())
files=[p for p in (S/'reused611').rglob('*') if p.is_file() and '__pycache__' not in str(p)]
files += [S/n for n in ('worker661.cjs','study661.py','run661.py','final661.py','anatomy661.py','reducers644.py','validate661.py','TARGET_RECOUNT.json')]
receipts=[]
for p in files:
 expected=subprocess.run(['git','show','99caea60:'+str(p.relative_to(ROOT))],capture_output=True,check=True).stdout
 assert expected==p.read_bytes(),p
 receipts.append(pin(p))
shutil.copytree(S/'reused611',D/'reused611',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
shutil.copytree(S/'generated/public',D/'generated/public',dirs_exist_ok=True)
for n in ('reducers644.py','TARGET_RECOUNT.json'):shutil.copy2(S/n,D/n)
manifest=json.loads((S/'GENERATED_MANIFEST.json').read_text()); pins={v['path']:v for v in manifest['files']};bulk=[]
for n in ('packets.jsonl','rows.jsonl','jobs.json'):
 p=S/'generated/main'/n;r=pin(p);assert r==pins[r['path']],r;bulk.append(r)
(D/'AUTHENTICATION.json').write_text(json.dumps(dict(commit='99caea60',files=receipts,saved661=bulk,raw_Eye_reads=0),indent=2)+'\n')
text=(S/'study661.py').read_text().split('def stage1():')[0].replace("S=ROOT/'results/r63_held_out_card_20261030'","S=ROOT/'results/repeat_map_delay_tension_20261030'").replace('2026-10-30T10:35:58+00:00','2026-10-30T11:26:26+00:00').replace('661000000','680000000').replace('detector661.cjs','detector680.cjs')
text=text.replace("ORDER=['K0','R_6_3','R_8_0','R_6_2','R_4_3']","ORDER=['S0_K0','S0_R_8_1','S0_R_6_1','S0_R_8_0','S0_R_6_3','S3_K0','S3_R_6_3','S3x_K0','S3x_R_6_3']")
(D/'study680.py').write_text(text)
(D/'detector680.cjs').write_text((S/'detector661.cjs').read_text())
text=(S/'worker661.cjs').read_text().replace('outside661','outside680').replace('[661000000,','[680000000,')
text=text.replace("key(q.id,core", "key(q.arm||q.id,core")
text=text.replace("let p=packet(q,b,core);", "let src=q.source==='S0'?b:require('./source680.cjs').repair(b,q.trial,q.source);let p=packet(q,src,core);")
(D/'worker680.cjs').write_text(text)
(D/'START.json').write_text(json.dumps(dict(utc='2026-10-30T11:26:26Z',step=680,lane=1,cap_seconds=10800,reserve_seconds=1500,worker_threads=1,Eye_reads=0,namespace=680000000,forbidden_steps=[613,662,668,670,671,674,675,676,678,679,'all above677 except own680 administrative filenames only']),indent=2)+'\n')
print('Authenticated',len(files),'code/config files and',len(bulk),'saved661 bulk files; nice',os.getpriority(os.PRIO_PROCESS,0))
