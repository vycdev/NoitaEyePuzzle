"""UNSUBMITTED checkpointed M1-3 R owner gate, then one conditional Eye run.

One numerical worker. SIGTERM requests a stop at the next case checkpoint;
the direct native puzzle child remains under its independent libproc watchdog.
On an abrupt controller death, resume waits for that watchdog's final receipt
before launching another child. Completed cases and consumed caps are retained.
Smoke mode uses separate seeds and an invented Eye stand-in, with no gate credit.
"""
import argparse,datetime as dt,json,math,os,random,signal,subprocess,sys,time
from pathlib import Path
import cr1197_common as c
import cr1197_fresh as fresh
from cr1197_solver import serialize
from cr1197_cipher import grade,encode

STOP=False
ABORT=False
def stopping(*_):
    global STOP
    STOP=True
signal.signal(signal.SIGTERM,stopping)
signal.signal(signal.SIGINT,stopping)
def aborting(*_):
    global STOP,ABORT
    STOP=True;ABORT=True
signal.signal(signal.SIGUSR1,aborting)

def atomic(path,value):
    path=Path(path);tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n');os.replace(tmp,path)
def read(path):return json.loads(Path(path).read_text())
def now():return dt.datetime.now(dt.timezone.utc)

class Job:
    def __init__(self,args):
        self.a=args;self.smoke=args.mode=='smoke';self.protocol=read(args.protocol)
        assert self.protocol['status']=='UNSUBMITTED' and self.protocol['workers']==1
        for p in self.protocol['pins']:
            assert p['path'] not in [self.protocol['Eye_cache_path'],'data/derived/messages.json'],'Eye must not be opened by the pre-gate pin verifier'
            assert c.pin(c.ROOT/p['path'])==p,('PIN_MISMATCH',p['path'])
        if self.smoke:
            forbidden={(c.ROOT/self.protocol['Eye_cache_path']).resolve(),(c.ROOT/'data/derived/messages.json').resolve()}
            def audit(event,args):
                if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)):
                    assert Path(os.fsdecode(args[0])).resolve() not in forbidden,'SMOKE_EYE_ACCESS_FORBIDDEN'
            sys.addaudithook(audit)
        if not self.smoke:
            assert args.execute_reviewed_request,'Production requires the reviewed request flag; no submission occurs here.'
            status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True,timeout=30)
            assert not ('english_kalevala' in status and 'running' in status),'Kalevala still owns the long-job slot'
        self.g=Path(args.state_dir).resolve();assert self.g.is_relative_to(c.BULK)
        for d in ['', 'inputs','outputs','answers','tmp','logs','books','receipts']:(self.g/d).mkdir(parents=True,exist_ok=True)
        for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(self.g/'tmp')
        os.environ['XDG_CACHE_HOME']=str(self.g/'cache')
        self.sp=self.g/'state.json';self.ph=c.pin(Path(args.protocol))['sha256']
        self.cap=35 if self.smoke else self.protocol['cap_seconds']
        if self.sp.exists():
            self.s=read(self.sp);assert self.s['protocol_sha256']==self.ph and self.s['smoke']==self.smoke
        else:
            assert not any((self.g/n).exists() for n in ['gate_inputs_seal.json','gate_jobs.json','OWNER_GATE_RESULT.json','eye_inputs_seal.json','inputs/Eye_framed_cache.json']), 'Existing experiment artifacts without state: preserve them and use a fresh namespace'
            self.s=dict(version=1,smoke=self.smoke,no_gate_credit=self.smoke,protocol_sha256=self.ph,
                        started_utc=now().isoformat(),phase='prepare_gate',completed={},active=None,events=[],eye_imports=0)
            self.save('start')
        self.s['controller_pid']=os.getpid()
        hours=.25 if self.smoke else self.protocol['max_hours']
        assert hours<=48 and 13*self.cap+1800<=48*3600
        self.deadline=dt.datetime.fromisoformat(self.s['started_utc'])+dt.timedelta(hours=hours)
        self.cfg=self.protocol['config']
    def save(self,event=None):
        self.s['updated_utc']=now().isoformat()
        if event:self.s['events'].append(dict(event=event,utc=self.s['updated_utc']))
        atomic(self.sp,self.s)
    def enough(self,seconds):return (self.deadline-now()).total_seconds()>=seconds
    def prepare_gate(self):
        if (self.g/'gate_inputs_seal.json').exists():
            seal=read(self.g/'gate_inputs_seal.json')
            assert seal['protocol_sha256']==self.ph and seal['smoke']==self.smoke
            for p in seal['inputs']+[seal['job_file']]:assert c.pin(c.ROOT/p['path'])==p
            return
        fresh.BULK=self.g;ns=fresh.generator();rows=[]
        start=1197503000 if self.smoke else self.protocol['plant_seed_start']
        nstart=1197503100 if self.smoke else self.protocol['null_seed_start']
        for i in range(4):
            lang='EN' if i%2==0 else 'FI';tag=f'gate_plant_{i}'
            p=fresh.plant(ns,start+i,self.cfg,lang,tag)
            rows.append(dict(tag=tag,kind='plant',index=i,language=lang,input=p['packet']['path'],answer=p['answer']['path']))
        for i in range(4):
            ct=read(c.ROOT/rows[i]['input'])['ct'];rng=random.Random(nstart+i);out=[]
            for row in ct:
                tail=row[49:].copy();rng.shuffle(tail);out.append(row[:49]+tail)
            assert out!=ct
            ip=self.g/f'inputs/gate_null_{i}.json';atomic(ip,dict(ct=out))
            rows.append(dict(tag=f'gate_null_{i}',kind='null',index=i,input=str(ip.relative_to(c.ROOT)),matched_plant=i,seed=nstart+i))
        atomic(self.g/'gate_jobs.json',rows)
        atomic(self.g/'gate_inputs_seal.json',dict(utc=now().isoformat(),rows=rows,
               inputs=[c.pin(c.ROOT/r['input']) for r in rows],job_file=c.pin(self.g/'gate_jobs.json'),
               protocol_sha256=self.ph,all_before_decode=True,no_Eye_read=True,smoke=self.smoke))
        self.s['phase']='gate';self.save('gate_inputs_sealed')
    def finalize_call(self,job):
        tag=job['tag'];rp=self.g/f'receipts/{tag}.resource.json';op=self.g/f'outputs/{tag}.json'
        m=read(rp);assert m['reaped']
        # Hash commitment is durable before the evaluator opens any answer.
        seal=dict(utc=now().isoformat(),output=c.pin(op) if op.exists() else None,monitor=c.pin(rp),input=c.pin(c.ROOT/job['input']))
        atomic(self.g/f'receipts/{tag}.seal.json',seal)
        o=read(op) if op.exists() and m['reason']=='EXIT' else dict(status='CAPPED',external_reason=m['reason'])
        row=dict(tag=tag,status=o['status'],native_seconds=o.get('seconds'),monitor_seconds=m['seconds'],seal=seal,
                 usable_output=m['reason']=='EXIT' and op.exists(),
                 within_declared_cap=o.get('seconds',0)<=self.cap,no_gate_credit=self.smoke)
        self.s['completed'][tag]=row;self.s['active']=None;self.save('completed_'+tag)
        return o
    def call(self,job,number):
        tag=job['tag'];op=self.g/f'outputs/{tag}.json';rp=self.g/f'receipts/{tag}.resource.json'
        if tag in self.s['completed']:
            row=self.s['completed'][tag]
            if row['seal']['output']:assert c.pin(op)==row['seal']['output']
            return read(op) if row.get('usable_output',False) else dict(status='CAPPED')
        # Previous hard-kill interruption: the original watchdog owns the child.
        # Wait only on its receipt/deadline, never inspect or signal another PID.
        if self.s.get('active'):
            active=self.s['active'];assert active['tag']==tag
            cutoff=min(self.deadline,dt.datetime.fromisoformat(active['watchdog_deadline'])+dt.timedelta(seconds=60))
            while not rp.exists() and now()<cutoff:
                if STOP:self.save('resume_wait_stopped');raise SystemExit(0)
                time.sleep(min(5,max(.1,(cutoff-now()).total_seconds())))
            if rp.exists():return self.finalize_call(job)
            self.s['completed'][tag]=dict(tag=tag,status='CAPPED',reason='Lost watchdog receipt after abrupt interruption; cap charged in full',seal=dict(output=None))
            self.s['active']=None;self.save('lost_attempt_charged_'+tag);return dict(status='CAPPED')
        if not self.enough(self.cap+60):raise RuntimeError('JOB_TIME_LIMIT: cannot admit a full equal-cap case')
        assert not op.exists() and not rp.exists(),'Unregistered old output: refuse overwrite or an extra fit'
        spec=dict(config=self.cfg,ct=read(c.ROOT/job['input'])['ct'],first_death=True)
        if self.smoke and job['kind'] in ['plant','null'] and number!=0:
            # Smoke exercises physical parsing/null proofs, never owner recovery.
            base=job if job['kind']=='plant' else read(self.g/'gate_jobs.json')[job['matched_plant']]
            answer=read(c.ROOT/base['answer']);spec.update(supplied=answer['key'],tau=answer['key']['tau'],sigma=answer['sigma'])
        txt=self.g/f'tmp/{tag}.txt';txt.write_text(serialize(spec,self.cap))
        atomic(self.g/f'inputs/spec_{tag}.json',spec)
        began=now();self.s['active']=dict(tag=tag,started_utc=began.isoformat(),cap=self.cap,
                         watchdog_deadline=(began+dt.timedelta(seconds=self.cap+5)).isoformat())
        self.save('launch_'+tag)
        lp=self.g/f'logs/{tag}.log'
        with lp.open('w') as f:
            runner=subprocess.Popen([c.PYTHON,str(c.ROOT/'scripts/cr1197_limit.py'),'--mode','libproc',
                 '--cap',str(self.cap+5),'--memory',str(6*1024**3),'--native','--receipt',str(rp),'--',
                 str(c.ROOT/self.protocol['engine']['path']),str(txt),str(op)],stdout=f,stderr=subprocess.STDOUT,cwd=c.ROOT)
            if self.smoke and ((number==0 and job['kind']=='plant') or tag=='eye_real'):
                # Give the lifecycle test a deterministic controller-stop window.
                # The independently timed native child keeps its original cap.
                time.sleep(5)
            while True:
                try:runner.wait(timeout=5);break
                except subprocess.TimeoutExpired:
                    if ABORT:runner.terminate()
                    self.s['active']['elapsed_seconds']=(now()-began).total_seconds();self.save()
        result=self.finalize_call(job)
        print(json.dumps(dict(tag=tag,status=result['status'],seconds=result.get('seconds'),smoke=self.smoke)),flush=True)
        return result
    def run_jobs(self,jobs,phase):
        for i,job in enumerate(jobs):
            if STOP:self.s['phase']=phase;self.save('graceful_checkpoint_stop');return False
            self.call(job,i)
        path=self.g/f'{phase}_outputs_seal.json';outs=[self.s['completed'][j['tag']] for j in jobs]
        if path.exists():assert read(path)['outputs']==outs
        else:atomic(path,dict(utc=now().isoformat(),outputs=outs,all_before_answer_reveal=True))
        return True
    def grade_gate(self,jobs):
        gs=[]
        from cr1197_readability import score
        for job in jobs:
            tag=job['tag'];row=self.s['completed'][tag];op=self.g/f'outputs/{tag}.json'
            o=read(op) if row.get('usable_output',False) else dict(status='CAPPED')
            ct=read(c.ROOT/job['input'])['ct']
            if job['kind']=='plant':
                answer=read(c.ROOT/job['answer']);assert answer['ciphertext']==ct
                assert o['status']!='UNSAT','FAILED_CONTROL: legal planted witness rejected'
                g=grade(o,answer,self.cfg);g['gate_success']=g['gate_success'] and row.get('within_declared_cap',True)
            else:
                if o['status']=='SAT':assert encode(self.cfg,o['key']|dict(tau=o['tau']),o['sigma'],o['plaintext'])==ct
                g=dict(status=o['status'],success=o['status']=='UNSAT',readability=score(o['plaintext']) if o['status']=='SAT' else None,
                       rule='Conservative: every null must have a full legality UNSAT proof; any SAT/CAPPED fails.')
            gs.append(g)
        passed=sum(g['gate_success'] for g in gs[:4])>=3 and all(g['success'] for g in gs[4:])
        for g in gs[:4]:g['gate_credit']=passed and not self.smoke and g['gate_success']
        result=dict(status='PASS' if passed else 'FAIL',grades=gs,smoke=self.smoke,no_gate_credit=self.smoke,
                    owner_gate_credit=passed and not self.smoke,
                    all8sealed_before_answer_reveal=True,rule='>=3/4>=98% with legal residual-equivalence/all-body re-encryption;4/4nullsUNSAT')
        path=self.g/'OWNER_GATE_RESULT.json'
        if path.exists():assert read(path)==result
        else:atomic(path,result)
        self.s['gate_result_pin']=c.pin(path);self.save('gate_graded');return passed
    def prepare_eye(self):
        if (self.g/'eye_inputs_seal.json').exists():return read(self.g/'eye_jobs.json')
        assert read(self.g/'OWNER_GATE_RESULT.json')['status']=='PASS'
        if self.smoke:
            ct=read(c.BULK/'assets/parent_control.json')['ct'];label='INVENTED_STANDIN'
        else:
            cache=self.g/'inputs/Eye_framed_cache.json'
            if cache.exists():
                raw=cache.read_bytes();assert c.hashlib.sha256(raw).hexdigest()==self.protocol['Eye_packet_sha256']
                self.s['eye_imports']=1;self.save('resume_from_own_framed_cache')
            else:
                assert not self.s.get('Eye_import_reserved'),'Interrupted raw import without a durable cache: no second import permitted'
                self.s['Eye_import_reserved']=True;self.save('reserve_single_Eye_import')
                raw=(c.ROOT/self.protocol['Eye_cache_path']).read_bytes()
                assert c.hashlib.sha256(raw).hexdigest()==self.protocol['Eye_packet_sha256']
                tmp=cache.with_suffix('.tmp');tmp.write_bytes(raw);os.replace(tmp,cache)
                self.s['eye_imports']=1;self.save('first_and_only_Eye_import')
            ct=json.loads(raw)['ciphertext'];label='EYE'
        pinp=self.g/'inputs/Eye_parent_input.json'
        atomic(pinp,dict(ct=ct,seeds=self.protocol['Eye_parent_seeds'] if not self.smoke else list(range(1197502200,1197502204))))
        outp=self.g/'inputs/Eye_parents.json';rp=self.g/'receipts/parent_builder.resource.json'
        aux=subprocess.Popen([c.PYTHON,str(c.ROOT/'scripts/cr1197_limit.py'),'--mode','libproc','--cap','300','--memory',str(6*1024**3),
                        '--receipt',str(rp),'--',str(c.ROOT/'scripts/cr1197_parent.py'),str(pinp),str(outp)],cwd=c.ROOT)
        while True:
            try:rc=aux.wait(timeout=1);break
            except subprocess.TimeoutExpired:
                if ABORT:aux.terminate()
        assert rc==0,'Parent builder interrupted/failed; no Eye decode permitted'
        parent_rows=read(outp);jobs=[]
        for i,packet in enumerate([ct]+[x['ct'] for x in parent_rows]):
            tag='eye_real' if i==0 else f'eye_parent_{i-1}'
            ip=self.g/f'inputs/{tag}.json';atomic(ip,dict(ct=packet))
            jobs.append(dict(tag=tag,kind='eye' if i==0 else 'parent',input=str(ip.relative_to(c.ROOT))))
        atomic(self.g/'eye_jobs.json',jobs)
        atomic(self.g/'eye_inputs_seal.json',dict(utc=now().isoformat(),label=label,smoke=self.smoke,
               jobs=jobs,inputs=[c.pin(c.ROOT/j['input']) for j in jobs],parent_certificates=[x['certificate'] for x in parent_rows],
               after_fresh_gate_PASS=True,one_logical_Eye_fit=True))
        self.s['phase']='eye';self.save('Eye_or_standin_inputs_sealed');return jobs
    def finish_eye(self,jobs):
        from cr1197_readability import score
        rows=[]
        for job in jobs:
            row=self.s['completed'][job['tag']];op=self.g/f'outputs/{job["tag"]}.json'
            o=read(op) if row.get('usable_output',False) else dict(status='CAPPED')
            if o['status']=='SAT':
                assert encode(self.cfg,o['key']|dict(tau=o['tau']),o['sigma'],o['plaintext'])==read(c.ROOT/job['input'])['ct']
            rows.append(dict(tag=job['tag'],status=o['status'],readability=score(o['plaintext']) if o['status']=='SAT' else None))
        atomic(self.g/'EYE_RESULT.json',dict(rows=rows,all5outputs_sealed=True,smoke=self.smoke,
                  parents_all_UNSAT=all(x['status']=='UNSAT' for x in rows[1:]),
                  review_required=rows[0]['status']=='SAT',external_post=False))
        self.s['phase']='complete';self.save('complete')
    def run(self):
        if self.s['phase']=='complete':return
        self.prepare_gate();jobs=read(self.g/'gate_jobs.json')
        if not self.run_jobs(jobs,'gate'):return
        if STOP:self.save('gate_checkpoint_stop');return
        passed=self.grade_gate(jobs)
        if not passed:self.s['phase']='complete';self.save('gate_FAIL_no_Eye');return
        if not self.smoke and not (self.g/'eye_inputs_seal.json').exists() and not self.enough(5*(self.cap+5)+600):
            self.s['phase']='complete';self.save('PASS_but_insufficient_remaining_budget_no_Eye');return
        eye_jobs=self.prepare_eye()
        if not self.run_jobs(eye_jobs,'eye'):return
        if STOP:self.save('Eye_checkpoint_stop');return
        self.finish_eye(eye_jobs)

def main():
    p=argparse.ArgumentParser();p.add_argument('--protocol',required=True);p.add_argument('--state-dir',required=True)
    p.add_argument('--mode',choices=['smoke','production'],required=True);p.add_argument('--execute-reviewed-request',action='store_true')
    args=p.parse_args();job=Job(args)
    try:job.run()
    except Exception as e:
        job.s['error']=repr(e);job.save('error_no_new_Eye_authorization');raise
    print(json.dumps(dict(phase=job.s['phase'],smoke=job.smoke,completed=len(job.s['completed']),eye_imports=job.s['eye_imports'])),flush=True)
if __name__=='__main__':main()
