#!/usr/bin/env python3
"""Results-only slot handoff. Never submits a scheduler request."""
from a27_eye957_common import *

def main():
    checkpoint('queue_before');started=time.monotonic()
    order=['H2','T1','H3','B2']
    remaining=[r for r in order if not (R/f'COST_{r}.json').exists()]
    if 'B2' not in remaining:remaining.append('B2')
    old=ROOT/'results/a27_speed_20261102'
    forecasts=read(old/'FORECAST.json')['forecasts']
    finished=[r for r in order if (R/f'COST_{r}.json').exists()]
    ref=finished[-1] if finished else 'L1'
    cost=read(R/f'COST_{ref}.json') if finished else read(ROOT/'results/a27_eye_run_952_20261103/COST_L1.json')
    books=read(old/'BOOKS.json')
    rows=[]
    for rule in remaining:
        cfg=read(old/f'GATE_CONFIG_{rule}.json')
        ratio=forecasts[rule]['gate_package_hours']/forecasts[ref]['gate_package_hours']
        search=max(0,cost['gate_all_elapsed']-cost['gate_collect_elapsed'])*cost['workers']/2*ratio
        collector=cost['gate_collect_elapsed']*ratio
        gate=search+collector
        runner=cost['runner_elapsed'] or 390.67828275
        eye=cost['eye_elapsed'] or 288.728080667
        other=max(120.237670417,cost['other_elapsed'])
        native=cost['gate_native_extra']*ratio
        provisions=[]
        for bid in sorted(set(cfg['books']+[11,84])):
            for prefix,suffix in [('pg','txt'),('text','txt'),('seq','npy')]:
                name=f'{prefix}{bid}.{suffix}';path=G/'books'/name
                if not path.exists():continue
                provisions.append(dict(book=bid,name=name,sha256=sha(path),bytes=path.stat().st_size,source=str(path.relative_to(ROOT)),sandbox_destination='books/'+name,public_url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'))
        for name in ['lm27.npy','lex27.json']:
            path=G/'books'/name
            provisions.append(dict(name=name,sha256=sha(path),bytes=path.stat().st_size,source=str(path.relative_to(ROOT)),sandbox_destination='books/'+name))
        offline=read(R/f'OFFLINE_{rule}.json')
        row=dict(name=f'{rule.lower()}_a27_step957_slot',step=957,draft_only=True,max_hours=cfg['max_hours'],command=[sys.executable,'-B','scripts/a27_eye957_slot.py','--rule',rule,'--mode','all','--resume','--workers','2','--root',f'results/a27_eye_run_957_20261103/generated/slot_{rule}'],original946_request=read(old/f'REQUEST_DRAFT_{rule}_A27.json'),rule=rule,label='REQUEST_DRAFT_ONLY',submitted=False,workers=2,reference_rule=ref,forecast_gate_all_minutes=gate/60,forecast_separate_collect_minutes=collector/60,forecast_runner_minutes=runner/60,forecast_eye_minutes=eye/60,forecast_total_awake_minutes=(gate+collector+runner+eye+other)/60,forecast_total_machine_minutes=(gate+collector+runner+eye+other+native)/60,forecast_is_extrapolation_not_bound=True,books=provisions,package_sha256=sha(old/f'PACKAGE_FREEZE_{rule}.json'),config_sha256=sha(old/f'GATE_CONFIG_{rule}.json'),offline_receipt=offline,offline_invocation=f'{sys.executable} -B scripts/a27_eye957_offline.py --rule {rule} --root {offline["root"]}',gate_invocation=f'{sys.executable} -B scripts/a27_eye957_slot.py --rule {rule} --mode all --resume --workers 2 --root results/a27_eye_run_957_20261103/generated/slot_{rule}',collector_invocation=f'{sys.executable} -B scripts/a27_eye957_slot.py --rule {rule} --mode collect --resume --workers 1 --root results/a27_eye_run_957_20261103/generated/slot_{rule}',follow_on_eye_contract=dict(authorized_in_step957=rule in ['H2','T1','H3'],prerequisites=['certified rule-specific gate pass','two exact947 stand-in parents, eight certified empty nulls','own rule-specific freeze committed and pushed before Eye access'],runner='scripts/a27_eye947_eye.py',validation='scripts/a27_eye947_validate.py',framing='933, drop c0,1027 characters, affine naming',null_seeds=read(ROOT/'results/a27_eye_run_20261102/AUTHORIZATION.json')['null_seeds'][rule],search_cap_seconds=900,one_shot=True,order='four certified nulls before parent',labels=['EYE_EMPTY','EYE_CANDIDATE','NULL_ACCEPTS','INCOMPLETE'],cap_is_not_rejection=True,B2_requires_new_owner_direction=rule=='B2'),job_sandbox='Copy pinned public files into the redirected generated/books directory before network denial. Frozen946 provision requires raw pg*.txt even when text*.txt exists. Set single-thread environment; redirect only common.G before importing946 dependent modules. Use the957 slot launcher, which has no expired task957 outer clock and preserves frozen946 internal caps. Rebuild libraries locally; do not write original results or scheduler REQUEST.json. Follow-on Eye work needs a fresh task accounting root and a new pushed per-rule freeze, never an automatic Eye invocation.')
        save(R/f'REQUEST_DRAFT_{rule}.json',row);rows.append(row)
    lines=['# Step957 remaining A27 slot package','','Results-only drafts; no scheduler request was written or submitted. Forecasts use the latest completed rule, frozen946 relative gate hours and two gate workers; collectors, runner and Eye are serial. They include both collections and a conservative native overlap charge, and remain extrapolations.','','|Rule|Gate all min|Separate collect min|Runner min|Eye min|Total machine min|','|---|---:|---:|---:|---:|---:|']
    for x in rows:lines.append('|'+x['rule']+'|'+ '|'.join(f'{x[k]:.3f}' for k in ['forecast_gate_all_minutes','forecast_separate_collect_minutes','forecast_runner_minutes','forecast_eye_minutes','forecast_total_machine_minutes'])+'|')
    lines+=['','Each REQUEST_DRAFT_RULE.json gives every book/model SHA, cache source and sandbox destination, the successfully tested offline one-shard invocation, unchanged gate/collect calls and conditional follow-on Eye contract. The offline test denies Python network connect/DNS and urllib access before importing the frozen runtime; it uses957 engineering seeds and earns no gate credit. B2 retains941 source/null seeds and full-text v3, and needs separate owner/orchestrator Eye authorization. Deferred H2/T1/H3 remain conditional under957.','','Provision the raw pg*.txt, normalized text*.txt, seq*.npy and model files listed by SHA. Raw bytes are necessary because frozen946 provision otherwise downloads a book even with its normalized copy present. The script copies only public local caches, then runs frozen946 ensure_runtime and one full-width shard. Native libraries must be rebuilt or copied with source/binary pins, and OPENINGS/CALIBRATION remain the frozen946 files.','','No long-job copy, lane3 clone or running job work directory was read or written. No REQUEST.json was created.']
    (R/'QUEUE957_A27.md').write_text('\n'.join(lines)+'\n')
    save(R/'QUEUE_SUMMARY.json',dict(rules=remaining,forecasts=[{k:v for k,v in row.items()if k.startswith('forecast')or k in ['rule','reference_rule']}for row in rows],submitted=False))
    charge('queue_package',time.monotonic()-started);checkpoint('queue_complete',rules=remaining)

if __name__=='__main__':main()
