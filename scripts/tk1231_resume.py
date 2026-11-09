"""Resume at the sealed panel boundary, never repeating a scientific call."""
from tk1231_tail import *
def finish_copyfree():
    # The owned coordinator has exited at git add, after all submitted calls
    # and COPYFREE_SEAL were written. Remove only our exact owned lock bytes.
    assert read(R/'COORDINATOR_STOPPED1231.json')['stopped_at_owned_lock']
    assert (R/'COPYFREE_SEAL1231.json').exists();live={}
    for event_row in [json.loads(line) for line in (R/'CHILDREN1231.jsonl').read_text().splitlines()]:
        if event_row['action']=='launch':live[event_row['pid']]=event_row
        else:live.pop(event_row['pid'],None)
    assert not live,'OWNED_CHILDREN_STILL_ACTIVE'
    marker=(G/'boundary_lock_marker.txt').read_bytes();lock=ROOT/'.git/index.lock';assert lock.read_bytes()==marker;lock.unlink();pushed('COPYFREE_FREEZE1231');f=read(R/'COPYFREE_FREEZE1231.json');outputs=[]
    for i in range(3):
        row=read(R/f'CALL_copyfree{i}.json');out=read(G/f'outputs/copyfree{i}.json');assert row['output']==pin(G/f'outputs/copyfree{i}.json');assert (G/f'outputs/copyfree{i}.seal.json').exists();outputs.append((out,row))
    assert read(R/'COPYFREE_SEAL1231.json')['all_sealed_before_grading']
    checkpoint('stage4a all unchanged copy-free outputs sealed; coordinator reloaded')
    rows=[]
    for i,(o,r) in enumerate(outputs):
        if i<2:
            a=read(G/f'answers/copyfree{i}.json');correct=sum(x==y for rr,ss in zip(o['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(rr,ss)) if o['keys'] else None;rows.append(r|dict(correct=correct,total=1027,success=correct is not None and correct>=1007))
        else:rows.append(r|dict(null=True,no_output=not o['keys']))
    powered=all(r['success'] for r in rows[:2]) and rows[2]['no_output'] and rows[2]['status'] in ['UNSAT','CAPPED'];dump('COPYFREE1231',dict(rows=rows,POWERED=powered,boundary_reloaded=True));checkpoint('stage4a copy-free pilot graded without repeats');return powered
if __name__=='__main__':
    powered=finish_copyfree()
    if powered:
        import tk1231_rungs as r
        if r.gate('copyfree',[],[],4231504000,'joint',pin(R/'COPYFREE1231.json')) and r.eye('copyfree'):exit()
    import tk1231_stage4 as s
    s.run(start='drop')
