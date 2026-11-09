"""Stop only this task's controller at a completed-design boundary."""
from cs1221_common import *
import signal

def capture():
 launches=[json.loads(s)for s in(R/'CHILDREN1221.jsonl').read_text().splitlines()if s.strip()]
 own=next(x for x in reversed(launches)if x.get('action')=='launch'and x.get('label')=='legacyEye_A30_1208');child=own['pid'];pp=int(subprocess.check_output(['ps','-o','ppid=','-p',str(child)],text=True).strip());cmd=subprocess.check_output(['ps','-o','command=','-p',str(pp)],text=True).strip();assert 'scripts/cs1221_tail.py'in cmd
 write(G/'controller_identity.json',dict(controller_pid=pp,owned_child_launch=own,command=cmd,utc=utc()));print('OWN_CONTROLLER_IDENTIFIED',pp,flush=True)

def watch():
 clock('owned_handoff_watch');disk('before_owned_handoff_watch',True);ident=read(G/'controller_identity.json');pid=ident['controller_pid'];p=R/'TAIL_DESIGN1221_COPYSPAN_CSHIFT_2_BUTTERFLY.json'
 while dt.datetime.now(dt.timezone.utc)<CUTOFF:
  heartbeat('owned_handoff_watch')
  if p.exists():
   row=read(p);cmd=subprocess.check_output(['ps','-o','command=','-p',str(pid)],text=True).strip();assert cmd==ident['command'],'CONTROLLER_ID_CHANGED'
   dump('TAIL_HANDOFF1221',dict(utc=utc(),completed_design=pin(p),name=row['name'],controller_identity=pin(G/'controller_identity.json'),action='SIGINT only the owned Python controller after a complete design; no numeric child call remains active at this boundary. Any in-flight owned Git subprocess is allowed to finish before new Git work.',reason='Interleave requested chart types and correct the tail-only conservative launch reservation; retain original native caps and hard global cutoff.',scientific_outputs_repeated=False))
   os.kill(pid,signal.SIGINT);time.sleep(10);print('OWNED_COMPLETED_DESIGN_HANDOFF',row['name'],flush=True);return
  time.sleep(.5)
 dump('TAIL_HANDOFF1221',dict(utc=utc(),action='NO_HANDOFF_BEFORE_CUTOFF',controller_identity=pin(G/'controller_identity.json')))
if __name__=='__main__':{'capture':capture,'watch':watch}[sys.argv[1]]()
