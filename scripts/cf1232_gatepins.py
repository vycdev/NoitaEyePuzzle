"""Exact committed gate-snapshot provenance; no ciphertext/answer payload reads."""
from cf1232_common import *
def snapshot_commit(path):
    expected=(ROOT/path).read_bytes()
    commits=subprocess.check_output(['git','log','--format=%H','--',path],text=True).splitlines()
    matches=[c for c in commits if subprocess.check_output(['git','show',c+':'+path])==expected]
    assert matches,path
    return matches[-1]
def pins(x):
    out=[]
    if isinstance(x,dict):
        if set(('path','sha256'))<=set(x):out.append(x)
        for v in x.values():out.extend(pins(v))
    elif isinstance(x,list):
        for v in x:out.extend(pins(v))
    return out
def main():
    clock('gate_snapshot_provenance');rows=[]
    for r in read(R/'INVENTORY1232.json')['rows']:
        name=r['name'];step=r['step']
        if step==1199:p='results/rgate_1199_20261108/GATE_FREEZE1199.json'
        elif step==1200:p='results/marathon105_1200_20261108/FREEZE1200.json'
        elif step==1201:p='results/hostvar_1201_20261108/GATE_FREEZE_RTL1201.json'
        elif step==1206:p='results/basepre_1206_20261108/LONG_DECODER_FREEZE1206.json'
        elif step==1209:p=f'results/pfxsplit_1209_20261108/GATE_FREEZE1209_{name}.json'
        elif step==1211:p=f'results/marathon107_1211_20261108/GATE_FREEZE1211_{name}.json'
        else:p=f'results/chartsplit_1213_20261109/GATE_FREEZE1213_{name}.json'
        snap=read(ROOT/p);commit=snapshot_commit(p);ps=pins(snap);details=[]
        for s in r['sources_at_gate_commit']:
            raw=subprocess.check_output(['git','show',commit+':'+s['path']]);assert sha(raw)==s['sha256'],(name,s['path'])
            named=[a for a in ps if a['path'].endswith(s['path'])]
            assert all(a['sha256']==s['sha256']for a in named),(name,s['path'],'FROZEN_PIN_MISMATCH')
            details.append(dict(path=s['path'],sha256=s['sha256'],exact_snapshot_source_equal=True,present_in_snapshot_pin_list=bool(named)))
        rows.append(dict(name=name,gate_snapshot=pin(ROOT/p),exact_snapshot_introduction_commit=commit,original_inventory_source_introduction_commit=r['gate_protocol_commit'],source_checks=details,gate_result=r['gate_receipt'],qualification='Snapshot-introduction commit is source-version provenance, not an assertion of the precise job launch timestamp. BASEPRE carries its immutable LONG_DECODER1206 snapshot into the1210gate job, as pinned by the published passed gate and1215collection.'))
    dump('GATE_PROVENANCE1232',dict(utc=utc(),rows=rows,protocols=len(rows),all_source_versions_equal=True,actual_launch_timestamps_not_inferred=True,Eye_parent_payload_reads=0,old_freezes_preserved=True,scope='Exact current gate-snapshot bytes and decoder source objects at the commit introducing those bytes. This supplements the earlier file-first-add references without changing any model, verdict, budget or call.'))
    checkpoint('exact gate-snapshot source provenance for all14inventory protocols')
if __name__=='__main__':main()
