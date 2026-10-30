"""Frozen one-worker campaign, one stream process at a time."""
import datetime,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
from scipy.special import betaincinv
import profile417 as x,report417 as r
ROOT=Path(__file__).resolve().parent;GEN=ROOT/'generated';P=x.P
TAGS=(197450000,197450001,270400000,270400001,270500000,270500001)
START=datetime.datetime(2026,10,30,1,40,10,tzinfo=datetime.timezone.utc)
CAP=10800;RESERVE=1200

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc);base=json.loads((ROOT/'START.json').read_text());elapsed=base['charged_prior_wall_seconds']+time.monotonic()-base['monotonic_baseline']
    # Mac is specified not to sleep; UTC elapsed conservatively includes the earlier turn.
    stamp={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed,'remaining_seconds':CAP-elapsed,'monotonic':time.monotonic()}
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(stamp,sort_keys=True)+'\n')
    print(json.dumps(stamp),flush=True)
    if elapsed>=CAP-RESERVE:raise RuntimeError('delivery reserve reached')
    return stamp

def packet(tag):
    b=(P/f'generated/solver/profile{tag}.input.json').read_bytes()
    manifest=json.loads((ROOT/'PRECHECK.json').read_text());row=next(v for v in manifest['inputs'] if v['tag']==tag)
    if len(b)!=row['bytes'] or hashlib.sha256(b).hexdigest()!=row['sha256']:raise ValueError('input hash')
    return json.loads(b)

def freeze():
    clock('before_freeze'); controls=json.loads((ROOT/'CONTROLS.json').read_text());assert controls['status']=='PASS'
    for tag in TAGS:packet(tag)
    files=['build417.py','kernel417.cpp','profile417.py','report417.py','source_probability417.py','source_helpers417.py','controls417.py','campaign417.py','PRECHECK.json','CONTROLS.json','START.json']
    obj={'status':'FROZEN','inputs':json.loads((ROOT/'PRECHECK.json').read_text())['inputs'], 'code':{name:digest(ROOT/name) for name in files},'binary_sha256':digest(GEN/'kernel417'), 'pilot':{'tags':list(TAGS[:1])+list(TAGS[2:3]),'seeds':[417010000,417010001],'proposals':65536,'repeat':True},'main':{'tags':list(TAGS),'seed_formula':'417100000+2*i+j','i':'0..5 in tag order','j':'0,1','proposals':1048576,'whole_case_seconds':600,'repeat':'each completed stream from empty directory'},'proposal':'one successful factor proposal conditional on first label in sorted reader bank; action rejection samples within each action; generation cap aborts, no resampled hits','depth':'zero-based global first failed body-major cell; complete=L; body and tick zero-based','verification':'every unique annotated factor witness individually physically replayed before class inclusion','score':'shared exact source probability once per global anonymous class; no selection','cap':'PARTIAL/UNKNOWN on 600-second whole case cap, never counted as a completed null','interval':'pointwise 95% Clopper-Pearson conditional; multiply by A/N for unconditional','forecast':'2 * (four N7 + four N9 pilot-scaled complete times plus audit, four N11 at 600s plus 266s audit allowance) + 1200 seconds; must fit remaining','timing':'monotonic elapsed phases; controller CPU and native child CPU separately; residuals include scheduling/idle; timing excluded from science equality','reconstruction':'lossless uint16 depth trace, hit rows, independent decoder/reducer and physical replay, exact source digest; empty repeat and exact deterministic report','limits':'no plaintext selection, accuracy, posterior, family comparison, or Eye input'}
    save(ROOT/'FREEZE.json',obj);clock('after_freeze')

def verify_freeze():
    obj=json.loads((ROOT/'FREEZE.json').read_text());
    for name,h in obj['code'].items():
        if digest(ROOT/name)!=h:raise ValueError('frozen source changed '+name)
    if digest(GEN/'kernel417')!=obj['binary_sha256']:raise ValueError('frozen binary changed')

def invoke(tag,seed,target,label,cap=600):
    clock('before_'+label);packet(tag);work=GEN/label
    if work.exists():raise ValueError('output directory is not empty: '+str(work))
    work.mkdir(parents=True);begin=time.monotonic()
    proc=subprocess.Popen([sys.executable,'-B',str(ROOT/'profile417.py'),str(tag),str(seed),str(target),str(work)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True,env={**os.environ,'TMPDIR':str(GEN/'tmp')})
    try:out,err=proc.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid,signal.SIGKILL);out,err=proc.communicate();status='PARTIAL_CAP'
    else:status='COMPLETE' if proc.returncode==0 else 'PARTIAL_ERROR'
    rec={'tag':tag,'seed':seed,'target':target,'status':status,'wall_including_startup':time.monotonic()-begin,'returncode':proc.returncode,'stdout':out,'stderr_tail':err[-4000:]}
    save(work/'status.json',rec);print(json.dumps(rec),flush=True);clock('after_'+label)
    return rec

def audit_case(tag,seed,target,label):
    clock('before_audit_'+label);work=GEN/label;p=packet(tag);s=r.reconstruct(p,work,seed,target);r.check_timing(json.loads((work/'timing.json').read_text()))
    k=s['hits'];n=s['draws'];lo=0. if not k else float(betaincinv(k,n-k+1,.025));hi=1. if k==n else float(betaincinv(k+1,n-k,.975))
    if max(abs(lo-s['ci95'][0]),abs(hi-s['ci95'][1]))>1e-12:raise ValueError('independent CP audit')
    clock('after_audit_'+label);return s

def pilot():
    verify_freeze();clock('before_pilot');results=[]
    for i,tag in enumerate((TAGS[0],TAGS[2])):
        seed=417010000+i;label=f'pilot{i}';first=invoke(tag,seed,65536,label)
        if first['status']!='COMPLETE':save(ROOT/'PILOT.json',{'status':'PILOT_STOP','reason':'pilot stream '+first['status'],'results':results+[first]});return
        s=audit_case(tag,seed,65536,label);second=invoke(tag,seed,65536,label+'_repeat')
        if second['status']!='COMPLETE':save(ROOT/'PILOT.json',{'status':'PILOT_STOP','reason':'pilot repeat '+second['status'],'results':results+[first,second]});return
        repeat=audit_case(tag,seed,65536,label+'_repeat')
        if s!=repeat or r.prose([s])!=r.prose([repeat]):raise ValueError('pilot repeat differs')
        tim=json.loads((GEN/label/'timing.json').read_text());results.append({'tag':tag,'seed':seed,'status':'COMPLETE','draws':s['draws'],'hits':s['hits'],'witnesses':s['witnesses'],'classes':len(s['classes']),'timing':tim,'repeat_wall':second['wall_including_startup']})
    base=json.loads((ROOT/'START.json').read_text());remaining=CAP-(base['charged_prior_wall_seconds']+time.monotonic()-base['monotonic_baseline'])
    # Twice the observed full-pipeline pilot time accounts conservatively for a
    # fresh full trace/witness/source reconstruction, then scale to 2^20.
    forecast=4*16*2*max(results[0]['timing']['whole'],results[0]['repeat_wall'])+4*16*2*max(results[1]['timing']['whole'],results[1]['repeat_wall'])+4*(600+266)
    required=2*forecast+RESERVE;status='PASS' if required<=remaining else 'PILOT_STOP'
    save(ROOT/'PILOT.json',{'status':status,'results':results,'forecast_seconds_one_twelve_stream_set_with_audits':forecast,'doubled_forecast_plus_reserve':required,'remaining_seconds':remaining,'reason':'forecast fits' if status=='PASS' else 'forecast plus reserve exceeds remaining cap'})
    clock('after_pilot');print(json.dumps({'pilot_status':status,'forecast':forecast,'required':required,'remaining':remaining}),flush=True)

def main():
    verify_freeze();assert json.loads((ROOT/'PILOT.json').read_text())['status']=='PASS';clock('before_main');results=[]
    for i,tag in enumerate(TAGS):
      for j in range(2):
        seed=417100000+2*i+j;label=f'main{i}_{j}';results.append(invoke(tag,seed,1048576,label))
        save(ROOT/'MAIN_STATUS.json',{'streams':results})
    # Seal before opening historical PROFILE; all partial files also included.
    files=[]
    for row in results:
        label=f"main{TAGS.index(row['tag'])}_{(row['seed']-417100000)%2}"
        for p in sorted((GEN/label).iterdir()):
            if p.is_file():files.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':digest(p)})
    save(ROOT/'MAIN_SEAL.json',{'status':'SEALED','streams':results,'files':files});clock('after_main_seal')

def repeat():
    verify_freeze();clock('before_repeat');seal=json.loads((ROOT/'MAIN_SEAL.json').read_text());results=[]
    for row in seal['streams']:
        if row['status']!='COMPLETE':continue
        tag,seed=row['tag'],row['seed'];i=TAGS.index(tag);j=(seed-417100000)%2;label=f'main{i}_{j}'
        first=audit_case(tag,seed,1048576,label)
        replay=invoke(tag,seed,1048576,label+'_repeat')
        equal=False
        if replay['status']=='COMPLETE':
            second=audit_case(tag,seed,1048576,label+'_repeat');equal=first==second and r.prose([first])==r.prose([second])
        results.append({'tag':tag,'seed':seed,'status':replay['status'],'exact_equal':equal})
        save(ROOT/'REPEAT_STATUS.json',{'streams':results})
        if replay['status']=='COMPLETE' and not equal:raise ValueError('deterministic replay mismatch')
    clock('after_repeat')

if __name__=='__main__':{'freeze':freeze,'pilot':pilot,'main':main,'repeat':repeat}[sys.argv[1]]()
