"""Step316 controller. One native child, no answer access in solver processes."""
import itertools,json,math,os,signal,subprocess,sys,time
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,history,canon

TAGS=list(range(289100000,289100008))+[270400000,270400001]+list(range(316100000,316100008))
MISSES=[289100001,289100003,289100005,289100007]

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

def setup():
    start=clock('stage1_before');save('STAGE1_PROTOCOL.json',dict(
        tags=TAGS,requested_replicates=4,native_seconds=120,whole_case_seconds=210,
        stage_limit_seconds=4500,stage_start_monotonic=time.monotonic(),
        resource_conflict='72 N9 runs times120s =8640 native seconds >4500 stage seconds, before scoring/control. Preserve per-run budget; execute deterministic priority schedule until stage cap, report missing replications, never claim full requested experiment.',
        schedule='Four seeds for each of the four289 misses, four seeds for N7 control197450000, one seed for each remaining packet. Additional replications only if4500s permits a whole210s case.',
        seed_formula='316010000 + 10*index_in_tags + replicate; N7control316019000+replicate',
        uncertainty='Draw-count-weighted raw class estimates. Exact exhaustive seed bootstrap for m<=4 (m^m ordered resamples), percentile95% intervals. Class/ball seed spread = sample SD of normalized estimates. Compare full radius9 neighborhood sets, not merely center strings.',
        classifier='DISCOVERY if planted class absent from pooled catalogue; otherwise NOISE if seed neighborhood sets disagree or pooled mass reverses original selection; INFORMATION only when all4 seed neighborhoods agree, chosen center is outside planted98% ball and pooled selected-minus-planted ball difference exceeds seed SD with bootstrap lower95%>0. Otherwise UNRESOLVED. Missing requested replicates cannot establish INFORMATION.',
        exact='Exact source likelihood is available at allN. N7 exact prior coefficients/oracle available; finite sampled N9 catalogue alone does not make complete class posteriors exact. Report N9 posterior as estimated, never recipe-score proxy.',
        pins={x:digest(ROOT/x) for x in ['search289.cpp','solver289.py','solver270.py','common.py','experiment316.py']},checkpoint=start))
    for tag in TAGS:plant(9,tag)
    plant(7,197450000)
    seal('STAGE1_INPUT_SEAL',[ROOT/f'generated/solver/packet{tag}.input.json' for tag in TAGS+[197450000]])
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'search289.cpp'),'-o',str(ROOT/'generated/search289')],check=True)

def stage1():
    setup();protocol=json.loads((ROOT/'STAGE1_PROTOCOL.json').read_text());begin=protocol['stage_start_monotonic']
    schedule=[(tag,rep) for tag in MISSES for rep in range(4)]+[(197450000,rep) for rep in range(4)]+[(tag,0) for tag in TAGS if tag not in MISSES]
    # Fill additional requested seeds in round-robin order, if remaining time allows.
    schedule += [(tag,rep) for rep in range(1,4) for tag in TAGS if tag not in MISSES]
    done=[]
    for tag,rep in schedule:
        if time.monotonic()-begin+210>4500:break
        seed=316019000+rep if tag==197450000 else 316010000+10*TAGS.index(tag)+rep
        stem=f's1_{tag}_{rep}';run(tag,stem,seed);done.append(dict(tag=tag,replicate=rep,seed=seed,stem=stem))
        save('STAGE1_PROGRESS.json',dict(rows=done,checkpoint=clock('stage1_run_checkpoint')))
    seal('STAGE1_OUTPUT_SEAL',[ROOT/f"generated/solver/{r['stem']}.output.json" for r in done])
    save('STAGE1_COMPUTE.json',dict(status='PARTIAL_STAGE_TIME_LIMIT' if len(done)<76 else 'COMPLETE',rows=done,missing=[dict(tag=t,replicate=r) for t in TAGS for r in range(4) if not any(x['tag']==t and x['replicate']==r for x in done)],checkpoint=clock('stage1_compute_checkpoint')))

if __name__=='__main__':stage1()
