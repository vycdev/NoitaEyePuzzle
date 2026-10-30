"""Frozen input-only pilot, optional descriptive probe, and conditional cohorts."""
import argparse,json,math,os,signal,subprocess,sys,time
from fractions import Fraction as Q
import common517 as c
c.install();c.history()
from encoder517 import Encoding,FibreEncoding,propose
import mass476
mass476.Encoding=FibreEncoding
from report517 import distribution,grade,pilot_summary
from experiment349 import plant,seal
from solver270 import physical,legal

def read(path):return json.loads((c.ROOT/path).read_text())
def pins():
    f=read('FREEZE.json')
    for path,want in f['pins'].items():assert c.digest(c.ROOT/path)==want,path
    for row in read('SOURCE_MANIFEST.json')['rows']:
        assert c.digest(__import__('pathlib').Path(row['path']))==row['expected'],row['path']

def prepare_freeze():
    c.clock('stage3_before')
    for f in ('REGRESSION.json','TINY_CONTROLS.json','REPORT_REHEARSAL.json'):assert read(f)['status']=='PASS'
    enc=read('ENCODER.json');tiny=read('TINY_CONTROLS.json')
    overhead=max(r['encoding_export_seconds'] for r in enc['N11_initial'])+max(read(f'generated/solver/tiny{r["tag"]}.output.json')['overhead_seconds'] for r in tiny['rows'])
    c.save('PREPARATION.json',dict(status='PASS',N11_initial=enc['N11_initial'],measured_overhead_per_seed=overhead,
        pilot_whole_cap=76,development_whole_cap=376,prior476_overhead=.11204537600815989,
        qualification='Measured observed overhead, not a runtime guarantee. Keep476 fixed76/376 caps; any excess stops the process.',
        checkpoint=c.clock('preparation_checkpoint')))
    p=dict(step=517,synthetic_only=True,one_arm='lazy inverse-card CEGAR',initial_read_columns=7,
        refinement='one earliest failing read per body; never block invalid plaintexts',
        native_seconds_per_seed=60,pilot_seeds=1,pilot_whole_cap=76,whole_cap=376,
        pilot_tags=[425200002,425200006],pilot_solver_seeds=[517200002,517200006],
        power='>=1/2 planted classes OR >=1/2 proven complete catalogues OR positive classes/native second>=56.7',
        baseline_classes_per_second=5.67,scaling_probe='optional one post-seal paired probe; same two packets, same seed each,300s native each,376s whole each; descriptive only, cannot release stages',
        development_tags=list(range(425200000,425200008)),development_seeds=4,development_seed_base=517210000,
        fibre_native_budget_per_packet=60,development_release='Only binding60s pilot POWER_PASS',
        development_pass='planted class discovered in>=6/8; report completion, exact posterior rank and98% ball separately',
        fresh_tags=list(range(517000000,517000006)),fresh_plants=4,fresh_nulls=2,
        fresh_release='development planted discovery>=6/8',
        rung_pass='>=3/4 planted classes at exact posterior rank1 or inside selected98% ball; both nulls empty or unreadable. Anonymous selected positive text conservatively counts as readable for null rejection. Unfinished null not accepted as clean.',
        null='unchanged425/349: preserve first7, uniform remaining labels excluding predecessor; no redraw',
        selection='exact Fraction source and full effective-key fibre masses only. All discovered fibres must complete before selection. Full posterior only if catalogue ALSO complete; otherwise label discovered-subset rank/ball.',
        cap_accounting='60s summed native solver wall time includes presolve across CEGAR/class-block restarts; fixed76s pilot and376s dev whole pipeline include startup, model, refinement, export, replay, Fraction scoring and fibres. Four60s discovery seeds plus one shared60s fibre budget in development. Output seal before grade.',
        forecast='N13 feasibility descriptive forecast only; no N13 generation/run',
        stage_caps_seconds=dict(regression=1200,encoding=4500,tiny=1800,total=14400),
        checkpoint=c.clock('stage3_frozen_before_pilot'))
    c.save('PROTOCOL.json',p)
    names=['common517.py','encoder517.py','campaign517.py','report517.py','regression517.py','controls517.py','render517.py','DESIGN.md','PROTOCOL.json']
    c.save('FREEZE.json',dict(pins={n:c.digest(c.ROOT/n) for n in names},
        source_manifest_sha256=c.digest(c.ROOT/'SOURCE_MANIFEST.json'),
        tiny_controls_sha256=c.digest(c.ROOT/'TINY_CONTROLS.json'),
        report_rehearsal_sha256=c.digest(c.ROOT/'REPORT_REHEARSAL.json'),checkpoint=c.clock('stage3_freeze_seal')))

def worker(tag,stem,mode):
    pins();p=read('PROTOCOL.json');packet=read(f'generated/solver/packet{tag}.input.json');start=time.monotonic()
    if mode in ('pilot','probe'):
        index=p['pilot_tags'].index(tag)
        propose(packet,stem,60 if mode=='pilot' else 300,p['pilot_solver_seeds'][index]);return
    rows={};seeds=[];complete=False
    for k in range(4):
        result=propose(packet,f'{stem}_r{k}',60,p['development_seed_base']+10*(tag%1000000)+k)
        seeds.append({a:b for a,b in result.items() if a!='classes'})
        for row in result['classes']:rows.setdefault(tuple(row['plaintext']),row)
        if result['complete']:complete=True;break
    remaining=60;fibres=[];ordered=[rows[t] for t in sorted(rows)];finished=True
    for row in ordered:
        if remaining<=0:finished=False;break
        f=mass476.fibre(packet,tuple(row['plaintext']),remaining,517220000+tag%1000000)
        fibres.append(f);remaining-=f['solver_seconds']
        if not f['complete']:finished=False;break
    dist=distribution(packet,ordered,fibres) if finished else None
    out=dict(tag=tag,classes=ordered,seeds=seeds,complete=complete,fibres=fibres,fibres_complete=finished,
        posterior_complete=complete and finished,distribution=dist,seconds=time.monotonic()-start)
    if dist and dist['selected'] is not None:
        selected=tuple(dist['selected']);key=rows[selected]['key']
        text=c.history().split(selected,packet['params']['lengths'])
        assert legal(key) and physical(key,text)==packet['ciphertext']
        out.update(selected_key=key,selected_text=text,exact_reencryption=True)
    c.save(f'generated/solver/{stem}.output.json',out)

def run_process(tag,stem,mode):
    pins();p=read('PROTOCOL.json');start=time.monotonic()
    cap=76 if mode=='pilot' else 376
    cmd=[sys.executable,'-B',str(c.ROOT/'campaign517.py'),'--worker',str(tag),stem,mode]
    child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    status='FINISHED'
    try:stdout,stderr=child.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        status='WHOLE_PIPELINE_CAP';os.killpg(child.pid,signal.SIGTERM)
        try:stdout,stderr=child.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate()
        progress=c.ROOT/f'generated/solver/{stem}.progress.json'
        partial=json.loads(progress.read_text()) if progress.exists() else {}
        c.save(f'generated/solver/{stem}.output.json',dict(tag=tag,classes=partial.get('classes',[]),complete=False,
            stats=partial.get('stats',dict(solver_seconds=0)),return_status=status,seconds=time.monotonic()-start,
            refinements=partial.get('refinements',[]),final_size=partial.get('final_size'),native_accounting='partial completed calls only; whole pipeline capped',posterior_complete=False))
    c.save(f'generated/solver/{stem}.process.json',dict(command=cmd,whole_cap=cap,seconds=time.monotonic()-start,
        returncode=child.returncode,stdout=stdout,stderr=stderr,status=status))
    if child.returncode and status=='FINISHED':raise RuntimeError(stderr)
    c.clock(stem+'_checkpoint');return read(f'generated/solver/{stem}.output.json')

def pilots(probe=False):
    before=c.clock('post_seal_probe_before' if probe else 'stage3_pilot_before');p=read('PROTOCOL.json');jobs=[]
    for tag in p['pilot_tags']:
        stem=('probe300_' if probe else 'pilot')+str(tag);c.clock(stem+'_before')
        result=run_process(tag,stem,'probe' if probe else 'pilot')
        jobs.append(dict(tag=tag,stem=stem))
        c.save('PROBE_PROGRESS.json' if probe else 'PILOT_PROGRESS.json',dict(rows=jobs))
        print(json.dumps(dict(stem=stem,classes=len(result['classes']),complete=result['complete'],stats=result['stats'],refinements=len(result.get('refinements',[])))),flush=True)
    seal('PROBE_OUTPUT_SEAL' if probe else 'PILOT_OUTPUT_SEAL',[c.ROOT/f'generated/solver/{j["stem"]}.output.json' for j in jobs])
    rows=[]
    for j in jobs:
        result=read(f'generated/solver/{j["stem"]}.output.json');packet=read(f'generated/solver/packet{j["tag"]}.input.json')
        g=grade(packet,result,read(f'generated/evaluator/packet{j["tag"]}.answer.json'))
        g.update(stats=result['stats'],initial_size=result.get('initial_size'),final_size=result.get('final_size'),
            variables=result.get('variables'),constraints=result.get('constraints'),seconds=result['seconds'],
            refinements=len(result.get('refinements',[])),solver_calls=len(result.get('calls',[])),pipeline_complete='return_status' not in result)
        rows.append(g)
    summary=pilot_summary(rows)
    if probe:
        summary['descriptive_power_rule_would_pass']=summary['status']=='POWER_PASS'
        summary['status']='POST_SEAL_DESCRIPTIVE_ONLY';summary['gate_credit']=0
    summary['checkpoint']=c.clock('post_seal_probe_checkpoint' if probe else 'stage3_checkpoint')
    c.save('POST_SEAL_PROBE.json' if probe else 'PILOT.json',summary)
    return summary.get('status')=='POWER_PASS'

def cohort(fresh=False):
    p=read('PROTOCOL.json');tags=p['fresh_tags'] if fresh else p['development_tags']
    c.clock('rung_before' if fresh else 'development_before')
    if fresh:
        from campaign349 import null_packet
        c.save('RUNG_GENERATION_SEAL.json',dict(freeze_sha256=c.digest(c.ROOT/'FREEZE.json'),tags=tags,
            checkpoint=c.clock('fresh_before_generation')))
        for tag in tags[:4]:plant(11,tag)
        for parent,tag in zip(tags[:2],tags[4:]):
            c.save(f'generated/solver/packet{tag}.input.json',null_packet(read(f'generated/solver/packet{parent}.input.json'),tag))
        seal('RUNG_INPUT_SEAL',[c.ROOT/f'generated/solver/packet{tag}.input.json' for tag in tags])
    jobs=[]
    for tag in tags:
        assert c.clock('cohort_budget')['remaining_seconds']>376+900,'four-hour cap reserve cannot fit next packet'
        stem=('rung' if fresh else 'dev')+str(tag);result=run_process(tag,stem,'cohort')
        jobs.append(dict(tag=tag,stem=stem))
    seal('RUNG_OUTPUT_SEAL' if fresh else 'DEVELOPMENT_OUTPUT_SEAL',[c.ROOT/f'generated/solver/{j["stem"]}.output.json' for j in jobs])
    rows=[]
    for i,j in enumerate(jobs):
        result=read(f'generated/solver/{j["stem"]}.output.json');packet=read(f'generated/solver/packet{j["tag"]}.input.json')
        if fresh and i>=4:
            rows.append(dict(tag=j['tag'],null=True,classes=len(result['classes']),selected=result.get('selected_text') is not None,
                clean=result['complete'] and not result['classes'],pipeline_complete='return_status' not in result))
        else:rows.append(grade(packet,result,read(f'generated/evaluator/packet{j["tag"]}.answer.json')))
    discovered=sum(x.get('planted_class_discovered',False) for x in rows)
    successes=sum(x.get('success',False) for x in rows)
    passed=(successes>=3 and all(x['clean'] for x in rows if x.get('null'))) if fresh else discovered>=6
    c.save('RUNG.json' if fresh else 'DEVELOPMENT.json',dict(status=('RUNG_PASS' if passed else 'RUNG_FAIL') if fresh else ('DEVELOPMENT_PASS' if passed else 'DEVELOPMENT_FAIL'),
        discovered=discovered,successes=successes,of=4 if fresh else 8,rows=rows,checkpoint=c.clock('rung_checkpoint' if fresh else 'development_checkpoint')))
    return passed

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--worker',nargs=3);ap.add_argument('--probe',action='store_true');ap.add_argument('--run',action='store_true');args=ap.parse_args()
    if args.worker:worker(int(args.worker[0]),args.worker[1],args.worker[2]);return
    if args.probe:pilots(True);return
    prepare_freeze()
    if not pilots():
        c.save('DEVELOPMENT.json',dict(status='NOT RUN',of=8,blocker='Binding NO_DISCOVERY_GAIN pilot stop'))
        c.save('RUNG.json',dict(status='NOT RUN',plants=4,nulls=2,blocker='Power gate not passed; no fresh packets generated'))
    elif cohort():cohort(True)
    else:c.save('RUNG.json',dict(status='NOT RUN',plants=4,nulls=2,blocker='Development planted discovery below6/8; no fresh packets generated'))
if __name__=='__main__':main()
