"""Complete inherited30core crosswalk; reads certificates, never a raw packet."""
from kt1110_catalogue import *
def main():
    clock('inherited30_core_crosswalk_before')
    source=ROOT/'results/deckfamily_1107_20261106/REDTEAM1107.json';old=read(source);assert old['status']=='REDTEAM_AGREES';rows=[]
    for r in old['rows']:
        M=recipe('TOPDECK' if r['recipe']=='H27' else r['recipe'],2);facts=r['core'];B=unary(M,1+max(f['position'] for f in facts));sets=[B[f['position']] for f in facts]
        assert len(sets)==2 and not sets[0]&sets[1]
        assert [str(v) for v in sets]==r['origin_sets'];assert [v.bit_count() for v in sets]==r['origin_counts']
        rows.append(dict(packet=r['packet'],recipe=r['recipe'],facts=facts,origin_counts=r['origin_counts'],sets=[str(v) for v in sets],exact=True))
    assert len(rows)==30 and sum(r['packet']=='Eye' for r in rows)==6
    primary_count=len(read(R/'CONTROLS1110.json')['inherited1104_cores']);assert primary_count==30
    write(R/'INHERITED30_CONTROLS1110.json',dict(status='PASS',inherited_Eye_cores=6,inherited_null_cores=24,primary_Stage1_records=primary_count,rows=rows,source=pin(source),raw_packet_read=False,qualification='All30records already passed the original Stage1control loop. This supplement crosswalks them to the committed1107literal-origin sets before fresh Eye access. CORE_REPLAY1110 used6in its inherited1104_cores counter, which describes the6Eye records rather than all30records; this receipt clarifies30total while preserving the original bytes. No plant, null, solver, numerical result or verdict is altered.'))
    clock('inherited30_core_crosswalk_complete',cores=30);checkpoint('complete all30 inherited1104 core records before Eye access')
if __name__=='__main__':main()
