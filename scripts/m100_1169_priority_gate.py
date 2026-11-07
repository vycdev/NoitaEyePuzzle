"""Priority owner gate, prospectively frozen; one numerical worker.

The existing controller completes its current TOFFOLI R rung, then its next
numerical launch waits in the resource supervisor. No running solver is stopped
or changed. Gate outputs are sealed in a separate immutable first-run snapshot.
"""
from m100_1169_common import *
from m100_1169_stage2 import grade
import m100_1169_stage3 as ladder
import shutil

def snapshot(row):
    if not row.get('output'):return row
    src=ROOT/row['output']['path'];dst=G/'priority_gate/first_outputs'/src.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    row['original_output']=row['output'];row['output']=pin(dst);return row

def main():
    pending=G/'priority_gate_pending.json';clock('priority_gate_queue_before')
    try:
        while True:
            x=read(R/'LADDER1169.json')
            if any(r['id']=='TOFFOLI19' and r['rung']=='R' for r in x['rows']):break
            if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>9000:raise RuntimeError('Priority gate queue awake boundary')
            time.sleep(2)
        rung=x['Lstar'].get('TOFFOLI19');assert rung is not None
        # Leave900awake seconds for the already queued design and Stage3delivery.
        ladder.STAGE_END=START+dt.timedelta(seconds=9000)
        freeze=dict(design='TOFFOLI19',rung=rung,stage3_priority=True,before_any_gate_case=True,selected_from_completed_frozen_ladder=True,model_selection_caps_unchanged=True,gate_cap_seconds=600,source_cap_seconds=120,gate_stop=ladder.STAGE_END.isoformat(),seeds=list(range(1169400000,1169400004)),null_seeds=list(range(1169450000,1169450004)),books='reserved indices4..7, unused in recovery development',success='>=3/4at>=1007/1027, legal joint residual equivalence, exact re-encryption, all4strict nulls UNSAT as a conservative unreadable certificate',sealing='All8first-run outputs snapshotted and sealed before any accuracy grade. Single-executor procedural separation, not OS/human blindness.',code=[pin(ROOT/p) for p in ['scripts/m100_1169_named.py','scripts/m100_1169_models.py','scripts/m100_1169_priority_gate.py','scripts/m100_1169_limit.py']])
        write(R/'GATE_PRIORITY_FREEZE1169.json',freeze);checkpoint('stage3 priority gate freeze before four fresh reserved cases')
        packets=[]
        for i in range(4):
            packet=ladder.produce('TOFFOLI19',i,gate=True)
            if packet.get('status')=='PASS':
                src=Path(packet['answer']);dst=G/'priority_gate/first_answers'/src.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);packet['original_answer']=packet['answer'];packet['answer']=str(dst)
            packets.append(packet)
        write(R/'PRIORITY_GATE_INPUT_SEAL1169.json',dict(packets=packets))
        outputs=[]
        for null in (False,True):
            for i in range(4):outputs.append(snapshot(ladder.call('TOFFOLI19',rung,packets[i],i,null=null,gate=True)))
        write(R/'PRIORITY_GATE_OUTPUT_SEAL1169.json',dict(outputs=[o.get('output') for o in outputs],all8slots_sealed_before_reveal=True))
        for i,o in enumerate(outputs[:4]):
            if o.get('output') and o.get('monitor',{}).get('reason')=='EXIT':o['grade']=grade(read(ROOT/o['output']['path']),read(packets[i]['answer']))
        good=sum(o.get('grade',{}).get('success',False) for o in outputs[:4]);passed=good>=3 and all(o.get('unreadable_certified',False) for o in outputs[4:])
        write(R/'PRIORITY_OWNER_GATE1169.json',dict(id='TOFFOLI19',rung=rung,status='PASS' if passed else 'FAIL',correct=[o.get('grade',{}).get('correct') for o in outputs[:4]],successes=good,outputs=outputs,packets=packets,authoritative_first_fresh_gate=True))
        clock('priority_gate_complete',successes=good,passed=passed);checkpoint('stage3 priority fresh gate first-run outputs sealed and graded')
    finally:pending.unlink(missing_ok=True)
if __name__=='__main__':main()
