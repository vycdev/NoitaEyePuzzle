"""Exercise the complete frozen report exporter with artificial data, before production."""
from common241 import *
import fit241,deliver241
clock('stage2_before_full_report_export_rehearsal')
fake=[dict(split='train' if g<32 else 'test',group=g,condition=cond,id=m,language='en' if g%2==0 else 'fi',c=c,score={'rank':[0,103,205,308,411,514][c]}) for g in range(64) for cond in ('I' if g<32 else 'IABCDE') for m in ('TC','O3','Q4') for c in range(6)]
p={'responses':[dict(condition='I',id=m,mean_T_response=.3) for m in ('TC','O3','Q4')],'measured_generation_plus_independent_validation_seconds':1.,'conservative4x_production_forecast_seconds':56.}
v={'packets':4032,'independent_decoded_characters':4140864,'distinct_written_destinations_audited':1035552}
a={'all_fitted_knots':18}
testroot=GEN/'report_rehearsal';(testroot/'notes/pending').mkdir(parents=True,exist_ok=True)
deliver241.ROOT=testroot;deliver241.verify=lambda _:None;deliver241.pin=lambda _:dict(sha256='0'*64);deliver241.clock=lambda _:None
for branch in ('PASS','MISS'):
    r,_=fit241.finalize(fake if branch=='PASS' else [dict(q,score={'rank':0}) for q in fake],False)
    data={'RESULTS.json':r,'VALIDATION_PRODUCTION.json':v,'INDEPENDENT_AGGREGATE_AUDIT.json':a,'PILOT.json':p}
    deliver241.read=lambda n:data[n]
    deliver241.deliver()
    report=(testroot/'notes/COPY_GRAPH_SOURCE_TRANSFER_20261029.md').read_text();pending=(testroot/'notes/pending/step241_IDEAS_ROWS.md').read_text()
    assert '4,032' in report and 'Procedural qualification' in report and len(report)>10000 and 'step241' in pending.lower()
save('REPORT_REHEARSAL.json',dict(status='PASS',complete_success_and_miss_renderers=2,actual_markdown_and_pending_exports=True,paths_owned_under_generated=True,artificial_rows=4032,heldout_scientific_scores_exposed=0))
clock('stage2_full_report_export_rehearsal_checkpoint_PASS')
