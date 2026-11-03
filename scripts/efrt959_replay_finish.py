"""Report-only repair and continuation; never reruns an existing census output."""
from efrt959_replay import *
def finish():
    clock('stage3_resume_before');pushed(R/'REPLAY_RESUME959.md')
    fr=read(R/'REPLAY_FREEZE.json')
    for p,h in fr['pins'].items():assert sha(ROOT/p)==h
    assert sha(G/'replay959.dylib')==fr['library_sha256']
    assert not (R/'REPLAY_RESULTS.json').exists(),'FINAL_RESULTS_ALREADY_PRESENT'
    ct=read(G/'EYE_INPUT.json')['ciphertext'];assert sha(G/'EYE_INPUT.json')==PACKET_SHA
    expected={'G1':[8,8,8,10,8,13,8,8,8],'BW':[8,8,8,10,8,13,8,8,8]};rows=[]
    for m in IDS:
        p=G/'replays'/f'EYE_REPLAY_{m}.json'
        if p.exists():z=read(p);assert m=='C1','UNEXPECTED_EXISTING_OUTPUT'
        else:z=solve(m,ct,'EYE_REPLAY_'+m)
        assert sha(ROOT/z['keys_path'])==z['keys_sha256']
        agrees=z['legal']==0 and(m not in expected or z['body_max_depths']==expected[m])
        row={**z,'label':'REPLAY_AGREES'if agrees else'REPLAY_DISAGREES','loaded_completed_output':m=='C1'}
        if m=='C1':
            old=read(ROOT/'results/c1k1_eye_run_20261102/EYE_RESULT.json')['predictions']['C1']['slopes']
            row['all82_slope_counts_match']=z['slope_violations']==[v['violations']for v in old]
            if not row['all82_slope_counts_match']:row['label']='REPLAY_DISAGREES'
        if z['legal']:
            import array
            a=array.array('i');a.frombytes((ROOT/z['keys_path']).read_bytes());texts=[]
            for k in range(0,len(a),5):
                key=list(a[k:k+(5 if m=='C1'else 3)]);pt=decode(m,key,ct);assert pt is not None and encode(m,key,pt)==ct
                texts.append(dict(key=key,text=[''.join('abcdefghijklmnopqrstuvwxyz '[v]for v in b)for b in pt]))
            write(R/'REPLAY_CANDIDATES.json',texts)
        rows.append(row);write(R/'REPLAY_RESULTS_CHECKPOINT.json',dict(rows=rows))
        if row['label']=='REPLAY_DISAGREES':break
    write(R/'REPLAY_RESULTS.json',dict(rows=rows));clock('stage3_checkpoint',labels=[x['label']for x in rows]);print([(x['model'],x['label'],x.get('legal'),x.get('body_max_depths'))for x in rows])
if __name__=='__main__':finish()
