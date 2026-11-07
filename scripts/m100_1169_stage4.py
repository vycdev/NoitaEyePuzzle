"""Long-job collection guard; the long-job clone is read only in this stage."""
from m100_1169_common import *

def main():
    clock('stage4_start');assert (R/'OWNER_GATE1169.json').exists(),'Stage3 must be checkpointed first'
    state_path=Path('/Users/vycdev/eyeloop/longjob/state');state=state_path.read_text().strip()
    if state.lower() not in ('finished','expired'):
        write(R/'LONGJOB1169.json',dict(state=state,status='NOT_ENDED',collected=[],submitted=False,reason='m69_queue_1082 is not finished or expired; explicit owner rule skips collection and refill until the next lane3 step. No long-job-copy or queue content opened.'))
        clock('stage4_complete',longjob=state);checkpoint('stage4 running long-job guard NOT_ENDED');return
    # The collector and refill implementation is selected from exact ready receipts,
    # only after the finished/expired state authorizes reading this job copy.
    ready=read(ROOT/'results/joint_passage_1088_20261106/COLLECT1088_READY.json')
    queue=read(ROOT/'results/joint_passage_1088_20261106/JOBQUEUE1088.json')
    write(G/'longjob_collection_context.json',dict(state=state,collector=ready,queue=queue))
    print('COLLECTION_AUTHORIZED',json.dumps(dict(state=state,context=str(G/'longjob_collection_context.json'))),flush=True)
    # Return to the executor for schema-specific validation, never mark this branch complete.
    write(R/'LONGJOB1169_IN_PROGRESS.json',dict(state=state,status='COLLECTION_IN_PROGRESS',context=pin(G/'longjob_collection_context.json')))
if __name__=='__main__':main()
