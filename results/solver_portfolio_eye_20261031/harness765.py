"""Single-threaded scheduler; at most two numerical child processes."""
import sys,subprocess,time,json,select,os
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));os.environ["XDG_CACHE_HOME"]=str(D/"generated/cache")
from runtime749 import *
WATCH=D/'generated/watch765'
def job(tag,backend,cap=240,mode='first',encoding='M1',dose=None,prefix='run'):
 stem=f'{prefix}_{tag}_{backend}_{encoding}'+('_'+dose if dose else '')
 return dict(tag=tag,backend=backend,cap=cap,mode=mode,encoding=encoding,dose=dose,stem=stem)
def row_from(j,exitcode):
 stem=j['stem'];wp=D/f'generated/{stem}.watch.json';watch=json.loads(wp.read_text()) if wp.exists() else {};op=D/f'generated/solver/{stem}.output.json';pp=D/f'generated/solver/{stem}.progress.json'
 if watch.get("stalled") or exitcode==3:return dict(**j,status="NOT_RUN",complete=False,classes=None,first_class=None,first_class_cpu=None,charged_cap=0,blocker="Three STARTUP_STALL attempts; no packet exposure",native_watch=watch)

 out=json.loads((op if op.exists() else pp).read_text()) if op.exists() or pp.exists() else dict(classes=[],complete=False,active='startup',stats={})
 if not op.exists():
  out.update(complete=False,censored=True,native_watch=watch);save(str(op.relative_to(D)),out)
 if exitcode not in [0,124,3]:raise RuntimeError(f'{stem} exit{exitcode}: '+(D/f'generated/{stem}.log').read_text()[-4000:])
 classes=out['classes'];r=dict(**j,status='COMPLETE' if out['complete'] else 'REACHED' if classes else 'UNKNOWN',complete=out['complete'],classes=len(classes),first_class=classes[0]['found_seconds'] if classes else None,first_class_cpu=classes[0]['found_cpu'] if classes else None,first_conflicts=classes[0].get('found_conflicts') if classes else None,conflicts=out.get('stats',{}).get('conflicts'),cpu=watch.get('cpu',out.get('cpu')),own_cpu=out.get('cpu'),wall=watch.get('wall',out.get('seconds')),output=str(op.relative_to(D)),output_sha256=digest(op),native_watch=watch,initial_cnf_sha256=out.get('initial_cnf_sha256'),physical_replay=all(v.get('physical_routines')==2 for v in classes),active=out.get('active'),calibration_before=out.get('calibration_before'),calibration_after=out.get('calibration_after'))
 if r['calibration_after'] is None:r['calibration_after']=calibration()
 save(f'generated/solver/{stem}.seal.json',dict(sealed=True,output=r['output'],sha256=r['output_sha256'],utc=clock(stem+'_sealed')['utc']))
 print('765_ROW',stem,r['status'],len(classes),r['cpu'],r['conflicts'],flush=True);return r

def batch(jobs,name,deadline=None,workers=2):
 assert workers<=2;rows=[];active={};todo=list(jobs)
 # Preserve resumable complete rows, never pool an identity twice.
 ledger=D/(name+'_UN GRADED.json'.replace(' ',''))
 if ledger.exists():
  rows=json.loads(ledger.read_text());done={r['stem'] for r in rows};todo=[j for j in todo if j['stem'] not in done]
 while todo or active:
  while todo and len(active)<workers:
   j=todo.pop(0)
   if deadline and time.monotonic()+j['cap']+2>deadline:
    rows.append(dict(**j,status='NOT_RUN',complete=False,classes=None,first_class=None,blocker='Full frozen cap cannot fit stage/global deadline'));save(ledger.name,rows);continue
   script='oracleworker765.py' if j['dose'] else 'worker765.py';args=[str(WATCH),j['stem'],str(j['cap']),str(D/script),str(j['tag']),j['stem'],str(j['cap']),j['mode'],j['backend'],j['encoding']]
   if j['dose']:args.append(str(D/f'generated/oracle/{j["tag"]}_{j["dose"]}.json'))
   log=(D/f'generated/{j["stem"]}.log').open('w');p=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT);active[p.pid]=(p,j,log)
  if not active:break
  for pid,(p,j,log) in list(active.items()):
   if p.poll() is not None:
    log.close();rows.append(row_from(j,p.returncode));save(ledger.name,rows);del active[pid]
  if active:select.select([],[],[],.5)
 # Frozen request order is restored before any consumer.
 order={j['stem']:i for i,j in enumerate(jobs)};rows.sort(key=lambda r:order[r['stem']]);save(ledger.name,rows);assert len(rows)==len(jobs)
 save(name+'_OUTPUT_SEAL.json',dict(sealed=True,rows=len(rows),outputs=[dict(stem=r['stem'],output=r.get('output'),sha256=r.get('output_sha256')) for r in rows],checkpoint=clock(name+'_checkpoint')))
 return rows
