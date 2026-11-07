"""Collect the completed null-only rerun and deliver the frozen tail continuation."""
from m100_1169_common import *
import m100_1169_tail_future as future

def main():
    clock('stage4_submit_before')
    basepath=ROOT/'results/tail_pilot_1078_20261105/REQUEST_DRAFT_1078_READY.json';base=read(basepath)
    done=read(ROOT/base['completed_index']['path']);old=len(done);duplicates=0;added={}
    for folder in ('tail_checkpoint_test','tail_checkpoint_test_long'):
        for p in sorted((G/folder/'calls').glob('*.json')):
            x=read(p);assert x['hits']==0 and x['exhaustive'] and x['status']=='EMPTY'
            kind=x['name'].rsplit('_',1)[1];key=f"null0:{kind}:{x['rank']}"
            row={k:x[k] for k in ('input_sha256','output_sha256','exhaustive','hits','status')}
            if key in done:
                assert done[key]['input_sha256']==row['input_sha256'];duplicates+=1
            else:done[key]=row;added[key]=pin(p)
    index=G/'tail_driver/COMPLETED1169.json';write(index,done)
    override=dict(name='english_kalevala_r0_a27_1169_part1',job_id='english_kalevala_r0_a27_1169_part1',step=1169,production_directory='generated/m100_1169/tail_driver/production',completed_index=pin(index),command='python -B scripts/m100_1169_tail_future.py --request results/marathon100_1169_20261107/REQUEST_DRAFT_1169_READY.json --run',purpose='Resume the frozen1059 English Kalevala R0 A27 tail, ranks1003–439002, preserving completed1078 and1169 null calls; unchanged key laws, packets and two-worker44h cap.')
    spec=dict(base_request=pin(basepath),overrides=override,added_hashes={p:pin(ROOT/p)['sha256'] for p in ('scripts/m100_1169_tail_future.py','scripts/m100_1169_tail_common.py','scripts/m100_1169_common.py','scripts/m100_1169_limit.py',str(index.relative_to(ROOT)))},status='READY',workers=2,max_hours=44,required_ignored_inputs=[pin(index)],new_completed_calls=len(added),duplicate_development_replays=duplicates,forecast_hours=base.get('forecast_hours',43.890925994),precheck=pin(R/'TAIL_PRECHECK1169.json'))
    path=R/'REQUEST_DRAFT_1169_READY.json';write(path,spec)
    # The production loader verifies every frozen old input and each new storage pin.
    effective=future.load_request(path);counts=future.preflight(effective)[-1]
    write(R/'TAIL_CONTINUATION1169.json',dict(status='READY',original_completed=old,new_completed=len(added),duplicate_development_replays=duplicates,counts=counts,index=pin(index),retained_resources=pin(R/'TAIL_PRECHECK1169.json'),forecast_hours=43.890925994,forecast95_upper_hours=43.9758,queue='JOBQUEUE1105/1101/1097/1095/1092/1088 retain the default1059tail; no qualified within10x overtaker.'))
    checkpoint('stage4 collect empty M69 and deliver checkpoint-tested tail continuation')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip();target=ROOT/'results/longjob/generated/REQUEST.json'
    submitted=False;reason=None
    if state not in ('finished','expired'):reason='Long-job state changed before submission: '+state
    elif target.exists():reason='Scheduler request path occupied; preserved without overwrite.'
    else:
        target.parent.mkdir(parents=True,exist_ok=True)
        # Exclusive creation prevents an unobserved parallel request from being overwritten.
        request={k:effective[k] for k in ('name','step','command','max_hours','workers','purpose')}
        with target.open('x') as f:json.dump(request,f,indent=2);f.write('\n')
        submitted=True
    write(R/'LONGJOB1169.json',dict(state='finished',status='COLLECTED_AND_SUBMITTED' if submitted else 'COLLECTED_NOT_SUBMITTED',submitted=submitted,reason=reason,delivery_commit=head,collection=pin(R/'longjob_m69/COLLECTED1169.json'),Eye_seeds=12884901888,null_seeds=29360128,verified_chunks=6306,retained_prefixes_verified=25,keys=0,readable_hits=0,continuation=pin(R/'TAIL_CONTINUATION1169.json'),request=pin(target) if submitted else None,workers=2,max_hours=44,source_clone_read_only=True,legacy_collection_scope='Only the old frozen job packets were authenticated by the requested collector; no legacy Eye packet was supplied to a MARATHON100 design.'))
    clock('stage4_complete',submitted=submitted);checkpoint('stage4 terminal collection and two-worker44h queue handoff')
if __name__=='__main__':main()
