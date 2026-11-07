"""PHASEWIDE owned single-worker puzzle research storage and supervision."""
from m101_1175_decoder import *
G=ROOT/'generated/pw1176';R=ROOT/'results/phasewide_1176_20261107'
START=dt.datetime.fromisoformat('2026-11-07T14:13:09+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
for p in (G,R,*[G/x for x in ('tmp','cache','logs','books','inputs','answers','outputs')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(G/'cache/pip'))
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 with (R/'CLOCK1176.jsonl').open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
 print(json.dumps(r),flush=True);assert now<DEADLINE;return r
def child(script,args,cap,tag,memory=6*1024**3):
 clock('child_before',tag=tag,cap=cap);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+20
 for i,mode in enumerate(('libproc','libproc','self')):
  lp=G/f'logs/{tag}_{i}.log';rp=G/f'logs/{tag}_{i}.monitor.json'
  with lp.open('w') as f:p=subprocess.run([PY,str(ROOT/'scripts/m101_1175_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode',mode,'--receipt',str(rp),'--',str(ROOT/script),*map(str,args)],stdout=f,stderr=subprocess.STDOUT)
  row=read(rp)|dict(tag=tag,attempt=i,log=pin(lp),supervisor_returncode=p.returncode)
  rp0=R/'CHILDREN1176.jsonl';part=0
  while rp0.exists() and rp0.stat().st_size>750000:part+=1;rp0=R/f'CHILDREN1176_part{part}.jsonl'
  with rp0.open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  if row['reason']!='MONITOR_FAULT':return row
 raise RuntimeError('All own-child memory monitors failed')
def call(spec,cap,tag,wide=False):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists(),tag
 script='scripts/pw1176_cpp.py' if wide and spec.get('config',{}).get('engine')=='CPP' else 'scripts/pw1176_wide.py' if wide else 'scripts/m101_1175_decoder.py'
 write(ip,spec|dict(seconds=cap-5));m=child(script,[ip,op],cap,tag)
 seal=dict(input=pin(ip),output=pin(op) if op.exists() else None,monitor=m,utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True);write(R/f'SEAL_{tag}.json',seal)
 o=read(op) if op.exists() and m['reason']=='EXIT' else dict(status='CAPPED')
 if wide:
  from pw1176_wide import physical_w
  if o['status']=='SAT':assert physical_w(spec['config'],o['key'],o['sigma'],o['plaintext'])==spec['ct']
  if o.get('prefix_witness'):
   w=o['prefix_witness'];assert physical_w(spec['config'],w['key'],w['sigma'],w['plaintext'])==prefix(spec['ct'],o['solved_horizon'])
 return {k:o.get(k) for k in ('status','seconds','solved_horizon','first_death_cell','first_death_bracket','exact_reencryption','nodes')}|dict(output=seal['output'],monitor=m)
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('pw1176_*')]+[str(R.relative_to(ROOT)),'notes/PHASEWIDE_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
 paths+=subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines()
 paths=[p for p in paths if (ROOT/p).exists() or subprocess.check_output(['git','ls-files','--',p],text=True).strip()]
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','PHASEWIDE1176: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retry limit')
def fold():
 subprocess.run(['git','fetch','origin','main'],check=True)
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],text=True).splitlines()
 for p in paths:
  if p.endswith('_IDEAS_ROWS.md') and not (ROOT/p).exists():
   (ROOT/p).parent.mkdir(exist_ok=True);(ROOT/p).write_bytes(subprocess.check_output(['git','show','origin/main:'+p]))
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes();rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();info=pin(p);marker=f'\n\n<!-- FOLDED1176 {p.name} {info["sha256"]} -->\n'.encode()
  if marker not in body:body+=marker+raw+b'\n'
  assert body[body.index(marker)+len(marker):][:len(raw)]==raw;rows.append(info);p.unlink()
 ledger.write_bytes(body)
 with (R/'FOLDS1176.jsonl').open('a') as f:f.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=rows,requested={n:any(Path(p).name==n for p in paths) for n in ('step1172_IDEAS_ROWS.md','step1174_IDEAS_ROWS.md')}))+'\n')
def mapchecks():
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
if __name__=='__main__':checkpoint(sys.argv[1])
