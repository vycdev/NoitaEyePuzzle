"""Replace one resource-invalid control, retaining all original receipts."""
from cdrag985_run import *
from cdrag985_recount import parse_input, position_physical
def run():
    clock('stage1_serial_repair_before')
    rows=read(R/'PILOT985.json')['rows'];skips=read(R/'PILOT985.json')['skips']
    old=next(x for x in rows if x['name']=='pilot_B2_A30_0_wrong1x_corrected')
    x=parse_input(G/f"calls/{old['name']}.in")
    clocks=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines()]
    a=next(r for r in clocks if r['stage']=='stage5_recount_before')
    b=next(r for r in clocks if r['stage']=='stage5_recount_checkpoint')
    overlap=b['awake_seconds']-a['awake_seconds']
    previous=read(R/'RECOUNT.json')
    write(R/'RECOUNT_PREFINAL985.json',dict(valid_final_snapshot=False,reason='Started before the final corrected control exited; superseded by the serial final recount.',snapshot=previous))
    write(R/'RESOURCE_EXCEPTION985.json',dict(
        before_replacement_data=True,search_workers=1,extra_audit_workers=1,overlap_seconds=overlap,
        overlap_start=a['utc'],overlap_end=b['utc'],strict_one_worker_rule_met=False,
        affected_control=old['name'],affected_control_input_sha256=old['input_sha256'],
        truth_calls_affected=0,gate_calls=0,eye_calls=0,
        remedy='Retain the overlapping control and first audit snapshot without credit. Replay exactly the same frozen input once serially, then rerun the independent audit only after observing the native process exit. This cannot erase the19-second resource exception, which is explicitly disclosed.',
        replacement='pilot_B2_A30_0_wrong1x_serial985',replacement_cap=60,
        old_snapshot_sha256=sha(R/'RECOUNT.json')))
    old['kind']='legacy_wrong_overlap';old['primary']=False;old['control_credit']=False
    name='pilot_B2_A30_0_wrong1x_serial985'
    r,h=call(name,x['ct'],x['crib'],x['A'],x['rule'],shape=x['target'],N=x['N'],domain=x['domain'],canonical=bool(x['canonical']),cap=x['cap'],frontier=x['frontier'],maxhits=x['maxhits'],escape=bool(x['escape']),truth=x['truth'])
    assert r['input_sha256']==old['input_sha256'],'resource replacement must be byte-identical'
    correct=[]
    for hit in h:
        assert position_physical(hit['plaintext'],hit['word'],hit['q'],x['rule'],x['A'],x['N'])==x['ct']
        correct.append(sum(v==w for a,b in zip(hit['plaintext'],x['truth']['plaintext']) for v,w in zip(a,b)))
    r.update(kind='wrong1x',plant=0,cell='B2/A30',S_star=old['S_star'],selected_correct=correct[0] if correct else None,all_correct=correct,all_reencrypt=True,exact_selected=bool(correct and correct[0]==1027),primary=True,menu_entry=old['menu_entry'],resource_replacement_for=old['name'])
    rows.append(r);write(R/'PILOT985.json',dict(rows=rows,skips=skips))
    clock('stage1_serial_repair_checkpoint',status=r['native']['status'],hits=len(h),input_identical=True)
if __name__=='__main__':run()
