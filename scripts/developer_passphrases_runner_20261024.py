"""External per-stage timeout and wall-clock guard for the supplied-key task."""
import argparse,ctypes,json,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/developer_passphrases_20261024'
DEADLINE=datetime(2026,10,24,20,34,18,tzinfo=timezone.utc).timestamp()
p=argparse.ArgumentParser();p.add_argument('stage');p.add_argument('--group',default='core');p.add_argument('--seconds',type=int,required=True);a=p.parse_args()
remaining=DEADLINE-time.time();assert remaining>60;cap=min(a.seconds,remaining-30)
cmd=[sys.executable,str(ROOT/'scripts/developer_passphrases_20261024.py'),a.stage,'--group',a.group,'--timeout',str(int(cap-5))]
aliases={'pairs':'developer_passphrase_pairs_20261024.py','h6':'developer_passphrase_h6_20261024.py','inspect':'developer_passphrase_inspection_20261024.py'}
if a.stage in aliases:cmd=[sys.executable,str(ROOT/'scripts'/aliases[a.stage])]
started=time.time();before=time.process_time();status='UNKNOWN';code=None
try:
 if sys.platform=='win32':ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
 with (OUT/'generated'/('LOG_'+a.stage+'_'+a.group+'.txt')).open('w',encoding='utf8') as log:
  try:r=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=cap,check=False);code=r.returncode;status='COMPLETE' if code==0 else 'FAILED'
  except subprocess.TimeoutExpired:status='TIMEOUT'
finally:
 if sys.platform=='win32':ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
 rec=dict(stage=a.stage,group=a.group,start_utc=datetime.fromtimestamp(started,timezone.utc).isoformat(),end_utc=datetime.now(timezone.utc).isoformat(),wall_seconds=time.time()-started,wrapper_cpu_seconds=time.process_time()-before,process_cap_seconds=cap,status=status,returncode=code,command=cmd)
 (OUT/('RUN_'+a.stage+'_'+a.group+'.json')).write_text(json.dumps(rec,indent=2)+'\n',encoding='utf8');print(json.dumps(rec));sys.exit(0 if status=='COMPLETE' else 1)
