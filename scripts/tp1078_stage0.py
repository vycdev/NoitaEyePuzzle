"""Exact named pins and corrected committed reservation metadata audit."""
from tp1078_common import *
STEPS={1004,*range(1006,1079)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def main():
    clock('stage0_before');groups={};checks=[]
    def check(p,h=None):
        p=Path(p);p=p if p.is_absolute()else ROOT/p;z=pin(p)
        if h is not None:assert z['sha256']==h,('PIN_MISMATCH',str(p),z['sha256'],h)
        checks.append(z);return z
    for label,action in [('tail',None),('m69',None),('queue',None),('scorer',None)]:
        before=len(checks)
        try:
            if label=='tail':
                d=read(TAIL/'REQUEST_DRAFT_1059_READY.json');check(TAIL/'REQUEST_DRAFT_1059_READY.json')
                for p,h in d['hashes'].items():check(p,h)
                for z in d['required_ignored_inputs']:assert (ROOT/z['path']).stat().st_size==z['bytes']
                check(ROOT/'scripts/m69c_989_longrun.py');check(TAIL/'TAIL_CONTROLS1059.json',d['controls_sha256'])
            elif label=='m69':
                f=read(OLD/'FREEZE989.json');check(OLD/'FREEZE989.json')
                for p,h in f['code_hashes'].items():check(p,h)
                for n,h in f['binaries'].items():check(OLD/'generated'/n,h)
                for p in ['scripts/m69r1064_resume.py','scripts/cp1072_run.py','scripts/cp1072_audit.py','scripts/cp1072_common.py','results/copy_premise_1072_20261105/NULLS1072_M69-09.json','results/copy_premise_1072_20261105/NULL_PUSH1072.json','results/copy_premise_1072_20261105/EYE1072_M69-09.json']:check(p)
                n=read(CP/'NULLS1072_M69-09.json');assert n['status']=='NULL_EMPTY'and n['nulls']==4
                commit=read(CP/'NULL_PUSH1072.json')['commit'];rel='results/copy_premise_1072_20261105/NULLS1072_M69-09.json'
                assert subprocess.check_output(['git','show',commit+':'+rel])==(ROOT/rel).read_bytes()
                for z in n['rows']:
                    assert z['complete']and not z['hits']
                    for k in ['input','output']:check(z[k]['path'],z[k]['sha256'])
                prev=read(CP/'EYE1072_M69-09.json');assert prev['covered_range']==[0,1739980800]and not prev['legal_keys']
                for k in ['output','seal']:check(prev[k]['path'],prev[k]['sha256'])
            elif label=='queue':
                for p in ['results/jobqueue_1056_20261105/REQUEST_DRAFT_1021_READY.json','results/jobqueue_1056_20261105/JOBQUEUE1056.json']:check(p)
                for p,h in read(ROOT/'results/jobqueue_1056_20261105/REQUEST_DRAFT_1021_READY.json')['hashes'].items():check(p,h)
            else:
                mp=ROOT/'results/a27_speed_20261102/MODEL_PINS.json';d=read(mp);check(mp)
                check(ROOT/'results/a27_speed_20261102/READABILITY_V3.md','cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69')
                meta=read(ROOT/'results/m69run_1064_20261105/HIT_PROTOCOL1064.json');check(ROOT/'scripts/a27_speed946_v3collect.py',meta['independent_scorer_sha256'])
                for z in meta['files']:check(z['path'],z['sha256'])
            groups[label]=dict(status='PASS',checks=len(checks)-before)
        except (AssertionError,FileNotFoundError)as e:groups[label]=dict(status='STOP_STAGE_PIN_FAILURE',error=str(e),checks=len(checks)-before)
    write(R/'PINS1078.json',dict(start_utc=START.isoformat(),groups=groups,checks=checks,workers=1,protected1009_touched=False,hard_cutoff_utc=(START+dt.timedelta(minutes=210)).isoformat()))
    node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
    src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
    exec(compile(src,'corrected1066_metadata1078','exec'),globals());inv=globals()['audit']('1078')
    write(R/'RESERVATIONS1078.json',dict(status='AUDITED_BEFORE_CALLS',audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},inherited_used_or_reserved_ids=inv['ids'],reserved_ids=[],used_ids=[],books=[],source='Existing frozen1059 English Kalevala crib list and preassigned D2 lists only; synthetic controls reuse frozen public source packets. No new book.',requested_steps=sorted(STEPS),own1078_metadata='This reservation; absent from pre-write inventory.',protected_policy=DENY,seeds='1078xxxxxx'))
    clock('stage0_checkpoint',groups=groups,observations=inv['observations'])
if __name__=='__main__':main()
