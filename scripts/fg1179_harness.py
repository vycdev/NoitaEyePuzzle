"""Serial puzzle calls, exact certifiers and owned libproc/wait4 children."""
from fg1179_common import *

def remaining(boundary=12600):return (START+dt.timedelta(seconds=boundary)-dt.datetime.now(dt.timezone.utc)).total_seconds()
def child(command,cap,tag,native=False,memory=6*1024**3):
    assert remaining()>cap+5,(tag,'TIME_LIMIT')
    rp=G/f'logs/{tag}.monitor.json';lp=G/f'logs/{tag}.log'
    cmd=[PY,'-B','scripts/fg1179_limit.py','--cap',str(cap),'--memory',str(memory),'--mode','libproc','--receipt',str(rp)]
    if native:cmd+=['--native']
    cmd+=['--',*map(str,command)]
    with lp.open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    mon=read(rp);mon.update(tag=tag,log=pin(lp));assert mon['reaped']
    with (R/'CHILDREN1179.jsonl').open('a')as f:f.write(canon(mon)+'\n')
    return mon

def call(name,ct,crib,tag,cap=600,inner=None,horizons=None):
    ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json'
    if op.exists():return read(op)
    spec=dict(name=name,ct=ct,crib=crib,seconds=(cap-10 if name=='TOFFOLI19' else cap)if inner is None else inner)
    if name=='TOFFOLI19':spec['horizons']=True if horizons is None else horizons
    write(ip,spec)
    mon=child(['scripts/fg1179_tnamed.py'if name=='TOFFOLI19'else'scripts/fg1179_psolver.py',ip,op],cap if name=='TOFFOLI19'else cap+15,tag)
    out=read(op)if op.exists()and mon['reason']=='EXIT'else dict(status='CAPPED',reason=mon['reason'])
    out['monitor']=pin(G/f'logs/{tag}.monitor.json');write(op,out)
    if out['status']=='SAT':
        from fg1179_reference import encrypt,public_charts
        from fg1179_pindependent import replay
        cert=(encrypt(out['plaintext'],out['key'],out['sigma'],public_charts())if name=='TOFFOLI19'else replay(name,out['key'],out['sigma'],out['plaintext']))==ct
        assert cert,'FAILED_INDEPENDENT_REENCRYPTION'
        assert all(len(x)==len(y) for x,y in zip(out['plaintext'],ct))
        out['independent_reencryption']=True;write(op,out)
    return out

def checkpoint(label):
    paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('fg1179_*')]+[str(R.relative_to(ROOT)),'notes/FORMGATE_20261107.md','notes/pending/step1179_IDEAS_ROWS.md']
    paths += ['generated/fg1179/.gitignore']
    paths=[p for p in paths if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','FORMGATE step1179: '+label],check=True)
    for _ in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('PUSH_FAILED')
