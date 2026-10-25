"""Timeout only task-owned child processes; never power/process settings."""
import argparse, json, os, subprocess, sys, time
import environmental_keys_20261025 as t
p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--seconds',type=int,default=3300);p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
t.clock('launch '+a.stage);remaining=t.DEADLINE.timestamp()-time.time();cap=min(a.seconds,remaining-900);assert cap>0
cmd=a.command[1:] if a.command and a.command[0]=='--' else a.command
assert cmd;start=t.utc();beg=time.monotonic();code=None;status='UNKNOWN'
candidate=t.ROOT/cmd[0]
if candidate.is_file():cmd[0]=str(candidate.resolve())
with (t.GEN/('LOG_'+a.stage+'.txt')).open('w',encoding='utf8') as f:
    try:
        r=subprocess.run(cmd,cwd=t.ROOT,env=os.environ.copy(),stdout=f,stderr=subprocess.STDOUT,timeout=cap,check=False);code=r.returncode;status='COMPLETE' if code==0 else 'FAILED'
    except subprocess.TimeoutExpired:status='OWN_CHILD_TIMEOUT'
    except OSError as ex:status='LAUNCH_FAILED';f.write(repr(ex)+'\n')
t.save('RUN_'+a.stage+'.json',dict(stage=a.stage,start_utc=start,finish_utc=t.utc(),seconds=time.monotonic()-beg,timeout_seconds=cap,status=status,returncode=code,command=cmd,process_policy='Only this child is owned and timeout-managed; no unrelated process or power setting action.'))
print(a.stage,status,code,round(time.monotonic()-beg,3),flush=True);sys.exit(0 if code==0 else 1)
