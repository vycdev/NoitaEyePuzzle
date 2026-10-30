"""Task-local one-worker controller; solver processes receive input only."""
import json,os,signal,subprocess,sys,time
from common import ROOT,save,clock,digest,history

def seal(name,paths):
    save(name+'.json',dict(files={str(p.relative_to(ROOT)):digest(p) for p in paths},checkpoint=clock(name)))

def plant(n,tag):
    p,ct,answer=history().make_case(n,4,tag)
    save(f'generated/solver/packet{tag}.input.json',dict(tag=tag,params=p,ciphertext=ct))
    save(f'generated/evaluator/packet{tag}.answer.json',answer)

def run(tag,stem,seed,cap=120,solver='solver289.py',whole=210):
    before=time.monotonic();clock(stem+'_before')
    cmd=[sys.executable,'-B',str(ROOT/solver),f'generated/solver/packet{tag}.input.json',stem,'--cap',str(cap),'--seed',str(seed)]
    child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    try:out,err=child.communicate(timeout=whole)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid,signal.SIGTERM);out,err=child.communicate(timeout=5)
        save(f'generated/solver/{stem}.output.json',dict(tag=tag,classes=[],selected_text=None,selected_key=None,accepted=False,stats={},seconds=time.monotonic()-before,return_status='WHOLE_CASE_TIMEOUT'))
        return
    if child.returncode:raise RuntimeError(err)
    result=json.loads((ROOT/f'generated/solver/{stem}.output.json').read_text())
    print(json.dumps(dict(stem=stem,seconds=result['seconds'],classes=len(result['classes']),stats=result['stats'])),flush=True)

