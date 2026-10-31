print('772_GATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
def git(args):
 import pty,select,errno
 master,slave=pty.openpty();p=subprocess.Popen(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],stdin=slave,stdout=slave,stderr=slave,env=dict(os.environ,GIT_PAGER='cat',PAGER='cat'));os.close(slave);chunks=[]
 while True:
  try:
   b=os.read(master,8192)
   if not b:break
   chunks.append(b)
  except OSError as e:
   if e.errno==errno.EIO:break
   raise
 os.close(master);rc=p.wait();assert rc==0,b''.join(chunks).decode();return b''.join(chunks).decode()
def wait():
 clock('stage4_gate_wait_before');gate=datetime.datetime(2026,10,31,12,30,tzinfo=datetime.timezone.utc);events=[]
 while True:
  now=datetime.datetime.now(datetime.timezone.utc);git(['fetch','origin','main']);lines=git(['log','origin/main','-50','--format=%H%x09%s']);matches=[s for s in lines.splitlines()if __import__('re').search(r'(?i)(?:step\s*771\b|\b771\b)',s)];entry=dict(utc=now.isoformat(),origin_head=lines.splitlines()[0].split()[0],step771_commit=matches[:1]);events.append(entry);save('ORIGIN_GATE_POLLS.json',events)
  if matches or now>=gate:
   save('ORIGIN_GATE.json',dict(open=True,reason='771 commit on origin'if matches else'12:30 UTC fallback',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),matches=matches,metadata_only=True,no770_771_note_result_reads=True));checkpoint('stage4_gate_open');return
  clock('stage4_gate_wait',origin_head=entry['origin_head'],not_before=gate.isoformat(),own_cpu_seconds_gate=time.process_time());time.sleep(min(60,max(1,(gate-now).total_seconds())))
def choose():
 import cohort772 as H
 clock('stage4_allocation_before');a=read(D/'MAIN_ALLOCATION.json');t=read(G/'pilot/TIMING.json')['components'];now=datetime.datetime.now(datetime.timezone.utc);remaining=14400-(now-START).total_seconds()-2700-60
 def forecast(a):
  n,small,rep=a['n'],a['small_n'],a['report_n'];orig=3*n+2*small+4*rep;counts={canon([2,3,False,'unfenced']):n,canon([1,0,False,'unfenced']):n,canon([1,0,False,'F4']):n,canon([2,0,False,'unfenced']):small};comp={k:t['source_'+k]*v/256 for k,v in counts.items()};comp['report_source_estimate']=rep*4*sum(t[k]for k in t if k.startswith('source_'))/1024;comp.update(codec=orig*t['codec']/1280,counter=orig*t['counter']/1280,null_channel=n*t['null_channel']/64,null_counter=n*t['null_counter']/64);return comp
 proposals=[]
 for change in[None,'report','small','large']:
  if change=='report':a['report_n']=0;a['shrink'].append('report-only NOT_RUN')
  if change=='small':a['small_n']=2048;a['shrink'].append('R63_W2 and K0_B3 to2048')
  if change=='large':a['n']=a['null_n']=4096;a['shrink'].append('four large cells to4096')
  comp=forecast(a);work=2*sum(comp.values());seconds=work/2;proposals.append(dict(change=change,n=a['n'],small=a['small_n'],report=a['report_n'],components=comp,doubled_worker_seconds=work,two_worker_forecast_seconds=seconds,remaining_after_validation20_delivery25=remaining,fit=seconds<=remaining))
  if seconds<=remaining:break
 a.update(forecast_components=comp,forecast_doubled_seconds=work,forecast_two_workers_seconds=seconds,time_limit_only=seconds>remaining);save('MAIN_ALLOCATION.json',a);save('PREMAIN_TIME_AUDIT.json',dict(proposals=proposals,wait_charged_to_stage4=True,unused_earlier_stage_minutes_borrowed=True,hard_stop_main_elapsed_seconds=11700,validation_reserve=1200,delivery_reserve=1500,allocated_minimum=4096))
 if(a['n'],a['small_n'])!=(read(D/'POWER.json')['n'],read(D/'POWER.json')['small_n']):
  p=H.power(a['n'],a['small_n']);save('POWER.json',p);s=state();s['powered']=p['powered'];seal(s)
 checkpoint('stage4_allocation',allocation=a)
if __name__=='__main__':globals()[sys.argv[1]]()
