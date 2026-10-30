"""Regenerate all scientific pilot/control outputs into new ignored storage."""
from common546 import *
from study546 import rows, fixtures, aggregate, export, pilotgate
from setup546 import family
import argparse
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    out=(D/args.output).resolve();assert out.is_relative_to(G.resolve()),'output must be task-local generated/'
    out.mkdir(parents=True,exist_ok=False)
    # The tracked FAMILY.json symlink points to this regenerable ignored table.
    if not (D/'FAMILY.json').exists():
        save('generated/FAMILY.json',dict(prototypes=[family(b,a) for b in BS for a in (27,30)],reader_counts='round(A*B/83), remaining A; round-half-up; every voice has at least one reader and one unused site',B41_equals_DUET83=True))
    checkfreeze()
    node('controls546.cjs',out/'graphs.json')
    graph=read(out/'graphs.json');controls=read(D/'CONTROLS.json')
    assert graph['hand_packet']['graph']==controls['hand_packet']
    for key in ('all_guaranteed','cross_block_accidental'):assert {k:v for k,v in graph[key]['graph'].items() if k!='details'}==controls[key]
    assert fixtures(out/'exporter')==controls['exporter']
    jobs=[dict(id=a,trial=t,stage='pilot') for t in balanced(546100000,8) for a in ARMS+['K0']];save('jobs.json',jobs,base=out)
    # Reproduction has a new bounded local deadline, never extends the historical run.
    node('worker546.cjs',out/'jobs.json',out/'packets.jsonl',dt.datetime.now(dt.timezone.utc).timestamp()+300,timeout=300)
    expected={pathlib.Path(x['path']).name:x for x in read(D/'PILOT_CHECKPOINT.json')['files']}
    checks=[]
    for name in ('jobs.json','packets.jsonl','packets.jsonl.scores.jsonl'):
        p=out/name;x=pin(p);assert x['bytes']==expected[name]['bytes'] and x['sha256']==expected[name]['sha256'],name;checks.append(x)
    rs=rows(out/'packets.jsonl.scores.jsonl');qs=rows(out/'packets.jsonl')
    from audit546 import audit
    for q,r in zip(qs,rs):audit(q,r)
    obj=export(out,'PILOT_SUMMARY',rs,8);assert pilotgate(rs)==read(D/'PILOT_GATE.json')
    for name in ('PILOT_SUMMARY.json','PILOT_SUMMARY.md'):assert (out/name).read_bytes()==(D/name).read_bytes()
    save('RECONSTRUCTION.json',dict(status='PASS',groups=len(qs),packet_and_score_hashes=checks,all_required_graph_controls=True,all_actual_name_exporter_branches=True,physical_graph_and_classifier_replayed=True,report_and_pilot_gate_exact=True,Eye_reads=0),base=out)
    print(json.dumps(dict(status='PASS',output=str(out.relative_to(ROOT)),groups=len(qs))),flush=True)
if __name__=='__main__':main()
