"""Task-local serialization and supervised cached M1 puzzle calls, no Eye input."""
import json,subprocess
from cr1197_common import *
from cr1197_cipher import grade

ENGINE=ROOT/'generated/cd1186/cd1186_solver'

def serialize(spec,seconds):
    cfg=spec['config'];key=spec.get('supplied');tau=spec.get('tau')
    def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
    def rows(v):return str(len(v))+'\n'+''.join(vec(x) for x in v)
    s=f'{seconds} {int(spec.get("first_death",True))} {cfg["r"]}\n'
    for k in ['periods','ranks','multipliers','powers','shifts']:s+=vec(cfg[k])
    for v in cfg['body_offsets']:s+=vec(v)
    s+=rows(spec['ct'])+rows(spec.get('crib',[]))+vec(spec.get('sigma',[]))+str(int(key is not None))+'\n'
    if key:s+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
    s+=str(int(tau is not None))+'\n'
    if tau is not None:s+=' '.join(map(str,tau))+'\n'
    return s

def call(spec,cap,tag):
    clock('stage3_before_'+tag)
    ip=BULK/f'inputs/{tag}.json';native=BULK/f'tmp/{tag}.txt';op=BULK/f'outputs/{tag}.json'
    assert not op.exists(),tag
    ip.write_text(json.dumps(spec|dict(seconds=cap),indent=2)+'\n');native.write_text(serialize(spec,cap))
    rp=OUT/f'RESOURCE_{tag}.json';lp=BULK/f'logs/{tag}.log'
    dump('INPUT_'+tag,dict(utc=utc(),input=pin(ip),native=pin(native),engine=pin(ENGINE),cap=cap,
                           Eye=False,hidden_plaintext='crib' not in spec,hidden_tau='tau' not in spec,
                           hidden_sigma='sigma' not in spec,hidden_AF_key='supplied' not in spec))
    with lp.open('w') as f:
        runner=subprocess.Popen([PYTHON,str(ROOT/'scripts/cr1197_limit.py'),'--mode','libproc','--cap',str(cap+5),
                           '--memory',str(6*1024**3),'--native','--receipt',str(rp),'--',str(ENGINE),str(native),str(op)],
                          stdout=f,stderr=subprocess.STDOUT,cwd=ROOT)
        began=time.monotonic()
        try:
            while True:
                try:rc=runner.wait(timeout=45);break
                except subprocess.TimeoutExpired:
                    print(json.dumps(dict(progress=tag,elapsed_seconds=round(time.monotonic()-began,1),cap_seconds=cap,
                                          input='synthetic ciphertext only',workers=1)),flush=True)
        finally:
            # Supervisor owns and reaps its native child. Never signal an unrelated PID.
            if runner.poll() is None:runner.wait()
    monitor=json.loads(rp.read_text())
    # Seal output commitment before any plaintext or answer is inspected.
    seal=dict(utc=utc(),input=pin(ip),output=pin(op) if op.exists() else None,resource=pin(rp),log=pin(lp),
              sealed_before_grading=True,supervisor_exit=rc)
    dump('SEAL_'+tag,seal)
    output=json.loads(op.read_text()) if op.exists() and monitor['reason']=='EXIT' else dict(status='CAPPED',external_reason=monitor['reason'])
    return output,monitor

def configs():
    cfg=json.loads((ROOT/'results/coldecay_1186_20261108/DECODER_FREEZE1186.json').read_text())['config']
    out={}
    for r in [3,6]:
        x=cfg.copy();x.update(r=r,tau_values=list(range(r)));out[r]=x
    return out

def preflight():
    a=json.loads((ROOT/'generated/mg1189/answers/ladder_0.json').read_text())
    output,monitor=call(dict(config=a['config'],ct=a['ciphertext'],supplied=a['key'],tau=a['key']['tau'],sigma=a['sigma']),30,'supplied_control')
    g=grade(output,a,a['config']);assert g['correct']==1027 and g['reencryption'],g
    dump('SOLVER_PREFLIGHT1197',dict(utc=utc(),grade=g,engine=pin(ENGINE),no_Eye_access=True,resource=pin(OUT/'RESOURCE_supplied_control.json')))

if __name__=='__main__':preflight()
