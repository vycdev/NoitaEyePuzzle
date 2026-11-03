"""Own-child Stage1 wall-clock enclosure; scientific search caps unchanged."""
from b2e964_own import *
import signal
mode=sys.argv[1];assert mode in ['frame','eye','finish']
rows=[json.loads(x)for x in(R/'CLOCK.jsonl').read_text().splitlines()];start=next(datetime.datetime.fromisoformat(x['utc']).timestamp()for x in rows if x['stage']=='stage1_collect_before');remaining=start+3600-time.time();assert remaining>0,'STAGE1_TIME_CAP'
args=['b2e964_finish.py']if mode=='finish'else['b2e964_eye.py',mode]+(['--rule','B2']if mode=='eye'else[])
p=subprocess.Popen([sys.executable,'-B',str(ROOT/'scripts'/args[0]),*args[1:]])
save(R/f'OWN_PROCESS_{mode}.json',dict(pid=p.pid,stage=mode,deadline_utc=datetime.datetime.fromtimestamp(start+3600,datetime.timezone.utc).isoformat()))
def stop(*a):
 if p.poll()is None:p.terminate()
signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
try:
 try:code=p.wait(timeout=remaining)
 except subprocess.TimeoutExpired:
  stop()
  try:p.wait(timeout=5)
  except subprocess.TimeoutExpired:p.kill();p.wait()
  save(R/f'STAGE1_CAP_{mode}.json',dict(label='INCOMPLETE',stage=mode,parent_fit=(G/'eye_B2/PARENT_SEARCH/SEARCH_STARTED.json').exists(),reason='60-minute Stage1 cap; no rerun'))
  raise SystemExit(2)
 raise SystemExit(code)
finally:
 if p.poll()is None:stop();p.wait(timeout=5)
