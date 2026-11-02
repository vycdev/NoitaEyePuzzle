from runtime903 import *
def run():
    from finalize901 import summary
    clock('VERIFY_BEFORE');t=time.monotonic();details={};total=0
    for p in sorted(G.glob('*/rows.jsonl')):
        if not (P/(p.parent.name.upper()+'.json')).exists():continue
        r=json.loads((P/(p.parent.name.upper()+'.json')).read_text());rows=[json.loads(l)for l in p.open()];n=r['parent']['n']
        assert len(rows)==2*n
        assert len({q['packet_id']for q in rows})==2*n
        groups={v:[q for q in rows if q['is_null']==v]for v in [False,True]}
        for flag,rr in groups.items():
            assert len(rr)==n and sorted(q['index']for q in rr)==list(range(n))
            assert all(q['joint']==bool(q['MAPW']and q['LATE5'])for q in rr)
            assert all(q['packet_id']==q['map_packet_id']==q['late_packet_id']for q in rr)
            assert summary(rr,r['machine'])==r['null' if flag else 'parent']
        for event in ['joint','LATE5','CMm5','JOINT51']:
            assert paired([q[event]for q in groups[False]],[q[event]for q in groups[True]])==r['paired'][event]
        assert not r['integrity_errors'];total+=len(rows);details[p.parent.name]=dict(parent_n=n,null_n=n,exact=True)
    f=json.loads((P/'REBUILD_FROZEN.json').read_text());pins={n:sha(P/n)==v['sha256']for n,v in f['code'].items()};assert all(pins.values())
    cross=json.loads((P/'CROSS_OBSERVER.json').read_text());assert cross['status']=='PASS'and not cross['flag_differences']and len(cross['cells'])==8
    main=json.loads((P/'MAIN.json').read_text())
    if main['cells']:
        assert main['label']==label903({k:verdict(v)for k,v in main['cells'].items()})
        assert all(v['verdict']==verdict(v)for v in main['cells'].values())
    ag=json.loads((P/'AGREEMENT_EN.json').read_text());assert ag['passed']==all(p>=.01 for p in ag['all_six_p'])
    save('VERIFICATION.json',dict(status='PASS',scope_line=SCOPE,cohorts=details,serialized_rows_rebuilt=total,frozen_hash_checks=pins,CMm5_exact_cells=8,scientific_parameters_repaired=False))
    charge('verification',t);clock('VERIFY_CHECKPOINT',rows=total)
if __name__=='__main__':run()
