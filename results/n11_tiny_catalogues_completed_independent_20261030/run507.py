"""Frozen census/pilot/seal/rebuild controller, one numerical worker at a time."""
import argparse,datetime,json,os,subprocess,time
from pathlib import Path
from core507 import *
from packets507 import generate
CODE=['packets507.py','enumerate507.cpp','named_oracle507.cpp','core507.py','oracle507.py','controls507.py','run507.py','compare507.py','DESIGN.md']
PILOT=[463000000,463000008,463000010]
START=datetime.datetime(2026,10,30,5,24,8,tzinfo=datetime.timezone.utc).timestamp()
LIMIT=14400;RESERVE=1200

def clock(stage,checkpoint=False):
    now=time.time();v=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_awake_seconds=now-START,research_remaining_seconds=START+LIMIT-RESERVE-now)
    with (ROOT/'CHECKPOINTS.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
    if not checkpoint:assert v['research_remaining_seconds']>0,'delivery reserve reached'
    return v

def freeze():
    clock('freeze_before');controls=json.loads((ROOT/'CONTROLS.json').read_text());assert controls['status']=='PASS'
    assert controls['frozen_source_route']['empty_rebuild']
    packets=json.loads((ROOT/'generated/PACKETS.json').read_text());assert len(packets)==12 and all(x['authenticated'] for x in packets)
    obj=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code={name:digest(ROOT/name) for name in CODE},controls_sha256=digest(ROOT/'CONTROLS.json'),input_closure_sha256=digest(ROOT/'INPUT_CLOSURE.json'),packets=packets,pilot=PILOT,case_timeout_seconds=1200,comparison_timeout_seconds_per_case=1200,hard_limit=LIMIT,delivery_reserve=RESERVE,forecast_rule='2 * (2 * (10 * max(N6 pilot time) + 2 * N7 pilot time) + 600) < research time remaining',success='All finite controls pass, all three fixed pilot loops complete, scatter replay every physical key, exact nonnegative key/source masses and normalized positive posterior; forecast passes. Otherwise PILOT_STOP or FAILED_CONTROL, unfinished cases NOT_RUN.',primary_centres='All positive-posterior classes maximizing the aligned ball at floor(total length/50); canonical simultaneous label-permutation distance. Ambient centres are a separately labelled fixture diagnostic only.',shared='Pinned synthetic factory and pinned source_probability with owned source_bounds adapter; no campaign/common/history execution. Source independent latent controls; core/key enumeration and priors separately authored.',rebuild='Empty owned destination; regenerate all input packets with native hash authentication, compile enumerator anew, enumerate and replay all keys, integrate all F/recipe masses and frozen source, regenerate all posterior/primary centres, compare to isolated producer tiny path and reconstruct numerical prose.')
    dump(ROOT/'FREEZE.json',obj);clock('freeze_checkpoint',True);return obj

def check_freeze():
    f=json.loads((ROOT/'FREEZE.json').read_text())
    for name,h in f['code'].items():assert digest(ROOT/name)==h,('frozen code changed',name)
    assert digest(ROOT/'CONTROLS.json')==f['controls_sha256']
    for row in f['packets']:assert digest(ROOT/'generated'/f"packet{row['tag']}.json")==row['json_sha256']
    return f

def do_case(tag,dest,likelihood,binary=None,packetroot=None):
    clock(f'{tag}_before');packet=json.loads(((packetroot or ROOT/'generated')/f'packet{tag}.json').read_text())
    cat,r=enumerate_packet(packet,dest,likelihood,binary=binary,timeout=1200)
    (dest/f'case{tag}.prose.txt').write_text(numerical_prose(cat)+'\n');clock(f'{tag}_checkpoint',True)
    print(json.dumps(r),flush=True);return cat,r

def pilot():
    check_freeze();clock('pilot_before');dest=ROOT/'generated/census';dest.mkdir(exist_ok=True)
    likelihood=frozen_flat_likelihood(ROOT/'generated');rows=[]
    try:
        for tag in PILOT:
            cat,r=do_case(tag,dest,likelihood);rows.append(r);dump(ROOT/'PILOT_PROGRESS.json',dict(rows=rows))
        n6=max(x['seconds'] for x in rows if x['tag'] in PILOT[:2]);n7=rows[2]['seconds']
        forecast=2*(2*(10*n6+2*n7)+600);remaining=clock('pilot_forecast_before')['research_remaining_seconds']
        passed=forecast<remaining
        out=dict(status='PASS' if passed else 'PILOT_STOP',rows=rows,forecast_seconds=forecast,research_remaining_seconds=remaining,all_complete=True,physical_replay=True,key_prior_normalization='Exact generator normalization established by proof and named-key directed-path controls; observed fibre event mass <=1.',twice_full12_and_reconstruction_fits=passed)
    except (AssertionError,subprocess.TimeoutExpired) as e:
        out=dict(status='FAILED_CONTROL' if isinstance(e,AssertionError) else 'PILOT_STOP',rows=rows,blocker=str(e),remaining='NOT_RUN')
    dump(ROOT/'PILOT.json',out);clock('pilot_checkpoint',True);return out

def census():
    check_freeze();assert json.loads((ROOT/'PILOT.json').read_text())['status']=='PASS'
    clock('census_before');dest=ROOT/'generated/census';likelihood=frozen_flat_likelihood(ROOT/'generated')
    receipts=list(json.loads((ROOT/'PILOT.json').read_text())['rows'])
    for tag in range(463000000,463000012):
        if tag in PILOT:continue
        cat,r=do_case(tag,dest,likelihood);receipts.append(r);dump(ROOT/'CENSUS_PROGRESS.json',dict(rows=sorted(receipts,key=lambda x:x['tag'])))
    cats=[json.loads((dest/f'case{tag}.catalogue.json').read_text()) for tag in range(463000000,463000012)]
    assert all(v['complete'] for v in cats)
    prose='\n'.join(numerical_prose(v) for v in cats)+'\n'
    (ROOT/'NUMERICAL_PROSE.txt').write_text(prose)
    paths=sorted(p for p in dest.iterdir() if p.is_file())+[ROOT/'NUMERICAL_PROSE.txt']
    seal=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cases=12,producer_results_opened=False,freeze_sha256=digest(ROOT/'FREEZE.json'),files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)) for p in paths],rows=sorted(receipts,key=lambda x:x['tag']))
    dump(ROOT/'INDEPENDENT_SEAL.json',seal);clock('census_seal_checkpoint',True);return seal

def check_seal():
    seal=json.loads((ROOT/'INDEPENDENT_SEAL.json').read_text());assert seal['cases']==12
    for row in seal['files']:
        p=ROOT/row['path'];assert digest(p)==row['sha256'] and p.stat().st_size==row['bytes']
    return seal

def rebuild():
    check_freeze();check_seal();clock('empty_rebuild_before');dest=ROOT/'generated/empty_rebuild';assert not dest.exists(),'empty destination required';dest.mkdir()
    generate(dest)
    binary=dest/'enumerate507';subprocess.run(['clang++','-std=c++17','-O3',str(ROOT/'enumerate507.cpp'),'-o',str(binary)],check=True)
    likelihood=frozen_flat_likelihood(dest);cats=[];rows=[]
    for tag in range(463000000,463000012):
        cat,r=do_case(tag,dest/'census',likelihood,binary=binary,packetroot=dest)
        old=ROOT/'generated/census'/f'case{tag}.catalogue.json';assert json.loads(old.read_text())==cat,('empty catalogue rebuild',tag)
        assert (dest/'census'/f'case{tag}.keys.tsv').read_bytes()==(ROOT/'generated/census'/f'case{tag}.keys.tsv').read_bytes()
        cats.append(cat);rows.append(r)
    prose='\n'.join(numerical_prose(v) for v in cats)+'\n';assert prose==(ROOT/'NUMERICAL_PROSE.txt').read_text();(dest/'NUMERICAL_PROSE.txt').write_text(prose)
    from compare507 import perform
    comparison=perform(dest/'census',dest/'comparison',rebuild=True)
    old=json.loads((ROOT/'COMPARISON.json').read_text());assert comparison['scientific']==old['scientific'],'comparison reconstruction'
    out=dict(status='PASS',cases=12,all_key_streams_identical=True,all_class_mass_source_posterior_primary_tables_identical=True,all_comparisons_identical=True,all_numerical_prose_identical=True,rows=rows,comparison_status=comparison['status'])
    dump(ROOT/'REBUILD.json',out);clock('empty_rebuild_checkpoint',True);return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['freeze','pilot','census','rebuild']);args=ap.parse_args()
    print(json.dumps(globals()[args.stage](),indent=2))
