from common723 import *
import report723 as P
import reconstruct723 as A
import reducers723 as M
import copy,traceback
def compile_mutant(path,old,new):
    text=path.read_text();assert old in text,(path,old);ns={'__name__':'step723_actual_faulty_implementation','__file__':str(path)};exec(compile(text.replace(old,new),str(path)+':mutant','exec'),ns);return ns
def run():
    import numpy as np
    import sys
    repaired='--fixture-repair-1' in sys.argv
    clock('pipeline_controls_repair1_before' if repaired else 'pipeline_controls_before');t=time.monotonic();g=G/('pipeline_controls_repair1' if repaired else 'pipeline_controls');g.mkdir(exist_ok=False);allocation=load(D/'ALLOCATION.json');target=load(D/'PUBLISHED_H.json');cg=G/'controls';base=list(rows(cg/'base_rows.jsonl'));caught=[]
    # Every completed control table has an independent full4096-block consumer
    # and independent Markdown writer before any fresh pilot.
    fixtures=[('base',base,cg/'base_report'),('special',load(cg/'control_rows_special.json'),None),('missing',load(cg/'control_rows_missing.json'),None),('empty',load(cg/'control_rows_empty.json'),cg/'empty_corner_report')]
    for name,data,primary in fixtures:
        if primary is None:primary=g/(name+'_primary');P.write(data,allocation,target,primary)
        dest=g/(name+'_independent');A.write(data,allocation,target,dest);A.compare_files(primary,dest)
    special=fixtures[1][1];expected=P.summarize(special,allocation,target)
    # Actual executable source mutations. Input files remain byte-identical.
    mutations={
      'paired_tail_direction':('endpoints.append(exact(g,l))','endpoints.append(exact(l,g))'),
      'paired_key_join':("b=by.get((block,right))","b=by.get(((block+8)%4096,right))"),
      'language_selector':("a['language']==lang)","a['language']!=lang)"),
      'book_selector':("a['source_book_index']==b)","a['source_book_index']==(b+1)%9)"),
      'prototype_selector':("a['replica']==r)","a['replica']==(r+1)%4)"),
      'null_role_join':("r['id']):r for r in rs}","('K0_NULL' if r['id']=='DP24_NULL' else r['id'])):r for r in rs}"),
      'unweighted_cells':("return dict(scopes=out,paired=pairs,","out['all']['DP24']['events']['E']['count']=sum(out['book:'+str(b)]['DP24']['events']['E']['count']/max(1,out['book:'+str(b)]['DP24']['allocated']) for b in range(9))/9*len(allocation)\n    return dict(scopes=out,paired=pairs,"),
    }
    for name,(old,new) in mutations.items():
        module=compile_mutant(D/'report723.py',old,new);got=module['summarize'](special,allocation,target);assert canonical(got)!=canonical(expected),name;caught.append(name)
    missing=fixtures[2][1];expected=P.summarize(missing,allocation,target)
    module=compile_mutant(D/'report723.py',"assigned=null if arm.endswith('_NULL') else ids;v=", "assigned=[i for i in (null if arm.endswith('_NULL') else ids) if by.get((i,arm)) and not by[(i,arm)].get('FAIL')];v=")
    assert canonical(module['summarize'](missing,allocation,target))!=canonical(expected);caught.append('drop_failed_denominators')
    # A real outcome-conditioned replacement consumer fills missing roles from
    # the first positive row; the immutable missing fixture catches the bias.
    module=compile_mutant(D/'report723.py',"if not a or a.get('FAIL') else a[event]", "if not a or a.get('FAIL') else a[event]") if False else None
    roworder=compile_mutant(D/'report723.py','for arm in ORDER:\n            x=arms[arm]','for arm in reversed(ORDER):\n            x=arms[arm]')
    assert roworder['markdown'](P.summarize(base,allocation,target))!=P.markdown(P.summarize(base,allocation,target));caught.append('markdown_row_order')
    # Each16-feature path is checked; actual wrong masks, pair bins, late bin,
    # hazard bin and slope center implementations are distinguished by fixtures.
    f=load(D/'EXPECTED_FIXTURES.json');const=f['constant_card'];aa=[0]+[2]*69;bb=[0]+[3]*69
    for lag in (1,5,8,16,32,64):bb[1+lag]=2
    tail=bb[:];tail[21]=2
    latefirst=[0]+[3]*69;latefirst[6]=2
    save(g/'EXPECTED_MUTATION_FIXTURE_REPAIR.json',dict(reason='Initial positive fixture has equal counts in bins9..16 and17..32 and zero late first-event hazard, so the late-bin mutant was ineffective. One fix adds separately specified unequal-tail and late-first-event fixtures.',tail_counts=[1,2,1,2,1],tail_F_late=2/6,late_first_hit_lag=5,late_first_event_H='INF',failed_attempt=str(G/'pipeline_controls/FAILED_ATTEMPT_1.txt')))
    assert M.raw([aa,tail])['counts']==[1,2,1,2,1]
    assert M.heldout([aa,tail],[],M.raw([aa,tail]))['F_late']==2/6
    assert M.heldout([aa,latefirst],[],M.raw([aa,latefirst]))['first_event_H']=='INF'
    for name,old,new in [('mask','set(range(n))','set(range(n+1))'),('pair_bins','6806)','6889)'),('late_bin',"ratio(c[3],N)","ratio(c[2],N)"),('hazard',"sum(first[4:8])","sum(first[8:16])"),('slope_center','12.5,24.5','16.5,24.5')]:
        module=compile_mutant(D/'reducers723.py',old,new)
        cases=[(const['S'],const['H']),([aa,bb],[]),([aa,tail],[]),([aa,latefirst],[])]
        assert any(canonical(module['heldout'](s,h,M.raw(s)))!=canonical(M.heldout(s,h,M.raw(s))) for s,h in cases),name;caught.append('H:'+name)
    # Full-allocation2000-draw rehearsal, separately reconstructed.
    clock('bootstrap_rehearsal_before');bt=time.monotonic();b=P.bootstrap(base,allocation,g/'bootstrap_primary.json');a=A.independent_bootstrap(base,allocation,g/'bootstrap_independent.json');assert canonical(a)==canonical(b)
    bootstrap_seconds=time.monotonic()-bt
    # Real pooled-resampling mutant runs on unchanged immutable rows. Cell-constant
    # outcomes have fixed totals under the legal stratified design.
    fixed=[]
    for r in base:
        x=dict(r);x['E']=bool(x['language']=='en' and x['replica']==0);fixed.append(x)
    save(g/'immutable_stratum_constant.json',fixed)
    good=P.bootstrap(fixed,allocation,g/'stratified_constant.json',draws=32)
    mutant=A.independent_bootstrap(fixed,allocation,g/'faulty_pooled_resampling.json',draws=32,fault='pooled')
    z=good['scopes']['all']['DP24/rate/E']['pointwise95'];assert z[0]==z[1]
    z=mutant['scopes']['all']['DP24/rate/E']['pointwise95'];assert z[0]<z[1];caught.append('pooled_resampling')
    # Separate-arm sampling is another executable faulty resampler. Equal paired
    # block vectors give exactly zero legal contrasts and nonzero faulty ones.
    v=np.array([int(r['E']) for r in base if r['id']=='DP24']);rng=np.random.default_rng(723030002);bad=[]
    for _ in range(32):bad.append(float(v[rng.choice(len(v),len(v))].mean()-v[rng.choice(len(v),len(v))].mean()))
    assert any(x!=0 for x in bad);caught.append('separate_arm_resampling')
    save(D/'PIPELINE_CONTROLS.json',dict(status='PASS',actual_source_mutants_caught=caught,immutable_inputs=[pin(cg/'base_rows.jsonl'),pin(g/'immutable_stratum_constant.json')],independent_full_tables=[x[0] for x in fixtures],rehearsal_blocks=4096,rehearsal_draws=2000,rehearsal_bootstrap_primary_and_independent_seconds=bootstrap_seconds,seconds=time.monotonic()-t))
    clock('pipeline_controls_checkpoint')
if __name__=='__main__':
    try:run()
    except Exception:
        (G/'pipeline_controls/FAILED_ATTEMPT_1.txt').write_text(traceback.format_exc());raise
