from common717 import *
def q(v):
    x=sorted(v);return {str(p):x[max(0,math.ceil(p*len(x))-1)] for p in (0,.025,.5,.975,1)} if x else {}
def main():
    clock('stage1_source_audit_before')
    node('source_audit717.cjs',OLD/'generated/main_packets.jsonl',G/'705_source_audit.jsonl',old=True,timeout=clock('stage1_source_run_before'))
    rs=list(rows(G/'705_source_audit.jsonl'));assert len(rs)==2048
    out={}
    for scope in ('all','en','fi'):
        a=[r for r in rs if scope=='all' or r['language']==scope];z={}
        for arm in ('K0','P5'):
            v=[r[arm] for r in a];s=lambda f:sum(x[f] for x in v)
            z[arm]=dict(n=len(a),donor_verified_body_ticks=s('body_tick_coverage'),donor_verified_body_tick_fraction=s('body_tick_coverage')/(1027*len(a)),paired_donor_ticks=s('pair_ticks'),paired_donor_opportunities=s('pair_opportunities'),realized_fraction=s('pair_ticks')/s('pair_opportunities'),intact_events=s('intact_events'),events=s('events'),durations={f:dict(histogram=dict(collections.Counter(t for x in v for t in x[f])),quantiles=q([t for x in v for t in x[f]])) for f in ('pair_runs','desired_durations','realized_event_ticks','intact_prefix_durations')})
        z['P5_to_K0_realized_coverage_ratio']=z['P5']['donor_verified_body_ticks']/z['K0']['donor_verified_body_ticks']
        z['tree_conditioning']={f:sum(r[f] for r in a) for f in ('treeAlteredEvents','treeAlteredDesiredLetters','preGoodLetters','treeLostLetters')};out[scope]=z
    summary=load(OLD/'MAIN_SUMMARY.json')['all'];nullP=summary['P5_NULL']['features']['J']['median'];nullK=65
    out['interpretation']=dict(coverage_definition='Union of framed body ticks matching their intended donor, present in at least two planned occurrences of that donor, with code-expanded duration and final letter-coordinate placement. Pair runs count contiguous jointly donor-correct ticks; overlapping events are unioned for coverage. Tree alteration compares final decoded letter slots with the pre-tree desired source, excluding frame-truncated slots.',source_rescale_trigger=not .80<=out['all']['P5_to_K0_realized_coverage_ratio']<=1.25,source_rescale='NONE; original duration divisor remains frozen unless separately recorded before machine runs.',historical_J_gain=summary['P5']['features']['J']['median']-summary['K0']['features']['J']['median'],P5_null_median_J=nullP,exposed_nearby_K0_null_J=nullK,null_gain=nullP-nullK,null_gain_over_original_gain=(nullP-nullK)/(summary['P5']['features']['J']['median']-summary['K0']['features']['J']['median']),nearby_null_comparison_scope='92 versus65 are exposed descriptive medians from separate nearby work, not a new paired null test.')
    save('STAGE1_SOURCE_AUDIT.json',out);clock('stage1_checkpoint')
if __name__=='__main__':main()
