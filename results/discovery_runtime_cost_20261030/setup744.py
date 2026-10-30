import datetime,hashlib,json,os,shutil,time
from pathlib import Path
R=Path(__file__).resolve().parent
REPO=R.parents[1]
def save(n,v): (R/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def pin(src,dst):
    dst=R/dst;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    return dict(source=str(src),copy=str(dst.relative_to(R)),sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),bytes=dst.stat().st_size)
if __name__=='__main__':
    assert not (R/'START.json').exists(), 'Use a new owned reproduction directory; preserve historical START'
    save('START.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic(),cap_seconds=14400,delivery_reserve=1500))
    pins=[]
    for name in ['sat555.py','common555.py','worker555.py']:
        pins.append(pin(REPO/'results/n11_discovery_new_paradigm_20261030'/name,'generated/code555/'+name))
    for name in ['sat555.py','common555.py','encoder517.py','encoder476.py','source_probability.py','source_bounds.py','worker738.py']:
        pins.append(pin(REPO/'results/rival_scale_discovery_20261030/discovery'/name,'generated/code738/'+name))
    for name in ['core738.py','model518.py']:
        pins.append(pin(REPO/'results/rival_scale_discovery_20261030'/name,'generated/code738/'+name))
    S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/n11_discovery_new_paradigm_20261030/generated')
    for tag in range(463000000,463000012):
        pins.append(pin(S/f'solver/packet{tag}.input.json',f'generated/solver/packet{tag}.input.json'))
        pins.append(pin(S/f'reference{tag}.json',f'generated/references/{tag}.json'))
    for tag in [555000000,555000001]:
        pins.append(pin(S/f'solver/packet{tag}.input.json',f'generated/solver/packet{tag}.input.json'))
        pins.append(pin(S/f'solver/P2_{tag}.output.json',f'generated/references/{tag}.json'))
        pins.append(pin(S/f'evaluator/packet{tag}.answer.json',f'generated/evaluator/packet{tag}.answer.json'))
    save('COPY_PINS.json',pins)
    save('STAGE1_PLAN.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),factorial=dict(codes=['555','738'],instrumentation=[False,True],order=['555_off','738_on','738_off','555_on'],repeats=6,tags=[463000000,463000006],note='six matched runs per cell, alternating the two historical timing fixtures; additional full12 identity suite on every relied-on path subject to stage limit'),calibration=dict(python='fixed 800000-iteration integer LCG',native='hashlib sha256 32MiB buffer, 8 passes'),cause_rule='CODE_PATH if median matched CPU ratio>=3; LOAD_OR_CORE if ratio<1.5 and (555 wall>=3*12.8 or calibration max/min>=1.5); NOT_REPRODUCED if ratio<1.5 and 555 wall<2*12.8; MIXED otherwise',detection='Before reading factorial ratios, run actual triple construction and triple solving; largest added CPU layer must match',stage_limit_seconds=2700))
