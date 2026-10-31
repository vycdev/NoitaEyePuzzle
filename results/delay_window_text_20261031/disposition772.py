print('772_SOURCE_DISPOSITION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
"""Post-validation disposition and editorial qualifications; never repairs sources."""
from base772 import *
import reduce772 as V

def finalize():
 clock('source_disposition_before')
 a=read(D/'GLOBAL_SOURCE_SCOPE_AUDIT.json');p=read(D/'PINNED_SCOPE_VALIDATION.json');o=read(D/'INDEPENDENT_ADDED_TIES_AND_CYCLES.json')
 assert a['global_violations']==15 and not a['pinned759_hard_failures'] and a['all_violations_outside_pinned_site_scope']
 assert p['passed'] and o['all_pass']
 initial=(G/'validation_launch0.log').read_text();assert 'AssertionError'in initial and 'base772.py'in initial and 'separate_source'in initial
 assert sha(D/'base772.py')==read(D/'PRECOHORT_SEAL.json')['code']['base772.py']
 save('FROZEN_SOURCE_FAILURE.json',dict(trigger='Original frozen all-source validator asserted the pre-cohort global no24 predicate; this required source check, not the late descriptive census, sets source_failed.',validator_log_sha256=sha(G/'validation_launch0.log'),traceback=initial[initial.index('Traceback'):],frozen_source_checker_sha256=sha(D/'base772.py'),late_scope_audit='DESCRIPTIVE only: counts and localizes the already-observed failure; never adds a gate',no_source_or_measurement_changed=True))
 before=state();old=read(D/'FINAL_LABEL.json');save('PRE_VALIDATION_LABEL.json',old)
 after=dict(before,source_failed=True);seal(after)
 z=read(D/'MAIN_TABLES.json');label=V.finalizer(z['decision']);assert label=='NO_SOURCE'
 f=dict(old,label=label,source_admission='FAILED global no24 condition; no source removed or redrawn',raw_census_only=True)
 save('FINAL_LABEL.json',f);(D/'MAIN_TABLES.md').write_text(V.renderer(z,label))
 # The tables have no decision-state fields; the numerical JSON is unchanged.
 # Rebuild the actual finalizer/renderer/adapter using serialized unchanged rows.
 rr=list(rows(G/'main/rows.jsonl'));assert dict(collections.Counter(r['id']for r in rr))==read(D/'COHORT_COUNTS.json')['actual'];V.validate(rr,'main')
 empty=G/'source_disposition_rebuild';empty.mkdir(exist_ok=False)
 save('decision.json',z['decision'],empty);assert V.finalizer(read(empty/'decision.json'))==label
 rendered=V.renderer(read(D/'MAIN_TABLES.json'),label);(empty/'MAIN_TABLES.md').write_text(rendered)
 assert rendered==(D/'MAIN_TABLES.md').read_text();assert state()==after
 disposition=dict(label=label,source_failed=True,failed_control=False,trigger='FROZEN_SOURCE_FAILURE.json (required original validator); late descriptive audit supplies counts only',reason='The frozen global source check fails on 1 pilot BACK3 source, 8 main BACK3 sources and 6 main unchanged W2 sources. The unedited759 sampler guarantees only site-touching no24 windows. A source failure maps to the explicit frozen NO_SOURCE branch, ahead of UNPOWERED. This is not a changed counter or a repair.',offending_sources=a['offending'],before_ledger=before,after_ledger=after,previous_provisional_label=old,raw_data_unchanged=True,case_removal=False,redraw=False,source_law_changed=False,gate_relaxed=False,strict_condition_retained=True,affected_cells=['R63_B3','K0_B3','R63_B3_NULL (inherited parent)','R63_W2'],unaffected_cells=['K0_W1','K0_F1'],empirical_status='SOURCE_FAILED: observed census retained, no admitted comparison; never called an unrun zero',source_failure_stop='Detected after the census during required final all-source checking; no further source draws or corrected cohort attempted',source_failure_not_logic_fix='Both no-value repairs remain2; no numerical logic repair was made. Enforcing a new source rejection law would alter the pinned sampler and is outside this step.',finalizer_rebuilt_from_serialized_decision=True,renderer_identical_to_actual_final_state=True,input_counts_asserted=True)
 save('SOURCE_DISPOSITION.json',disposition)
 save('VALIDATION.json',dict(passed=False,status='GLOBAL_SOURCE_CHECK_FAILED',remaining_checks_in_progress=False,source='GLOBAL_SOURCE_SCOPE_AUDIT.json',disposition='SOURCE_DISPOSITION.json',pinned_scope_checks='PINNED_SCOPE_VALIDATION.json',independent_added_ties_and_cycles='INDEPENDENT_ADDED_TIES_AND_CYCLES.json',all_other_checks_passed=True,raw_data_unchanged=True,repairs=read(D/'REPAIRS.json'),startup_stalls=0,final_label=label,clock=clock('source_disposition_complete')))
 c=read(D/'CONTROL_CHECKLIST.json');c['final_source_disposition']='SOURCE_DISPOSITION.json';c['global_source_check']='FAILED in final census; initial64-per-cell audits passed';save('CONTROL_CHECKLIST.json',c)
 e=read(D/'EXECUTION_AUDIT.json');e['late_source_failure']='GLOBAL_SOURCE_SCOPE_AUDIT.json; 15 sources fail the broader no24 check, zero fail pinned759 site-scoped hard checks; no values removed, source changed or cohort redrawn';save('EXECUTION_AUDIT.json',e)
 checkpoint('source_disposition',label=label)

def editorial():
 p=ROOT/'notes/DELAY_WINDOW_TEXT_20261031.md';t=p.read_text()
 old='All64sources per BACK cell passed direct equalities, fork and no24 checks, plus likelihood and imposed-bin audits against unchangedW2.'
 new='The initial64sources per BACK cell passed direct equalities, fork and the broader global no24 check, plus likelihood and imposed-bin audits against unchangedW2. The all-source final audit later found15 sources with a global post-fork equal run of24: one pilot BACK3 source, eight main BACK3 sources and six main unchangedW2 sources. All15 runs avoid selected sites and pass the pinned759 hard check, whose no24 rule covers only windows touching accepted sites. The broader task condition remains binding; no offending source was removed, redrawn or reclassified as passing. The frozen source-failure branch therefore returns **NO_SOURCE**, ahead of the provisional UNPOWERED result. Raw census numbers below are descriptive observations from the failed-admission cohort, not an admitted comparison. [Scope census](../results/delay_window_text_20261031/GLOBAL_SOURCE_SCOPE_AUDIT.json), [source disposition and final ledger](../results/delay_window_text_20261031/SOURCE_DISPOSITION.json).'
 assert old in t;t=t.replace(old,new)
 t=t.replace('Validation: every original passes','Overall validation **fails the global source condition**. The remaining checks pass: every original passes')
 t=t.replace('See [execution audit](../results/delay_window_text_20261031/EXECUTION_AUDIT.json).','A pre-gate scheduling mistake overlapped two numerical audits for1.678002seconds; it is disclosed and was not repeated. See [execution audit](../results/delay_window_text_20261031/EXECUTION_AUDIT.json).')
 t=t.replace('all final sources pass separate added-equality checks','all final sources pass separate added-equality checks (which does not rescue the distinct no24 failure)')
 t=t.replace('The single allowed no-value repair retained every pilot row, source and packet byte-for-byte and retained the original frozen pins; the authenticated audit permits only that clock-call repair and its audit adapter. [Repair replay](../results/delay_window_text_20261031/NO_VALUE_FIX1_REPLAY.json).','Both allowed no-value repairs retained measured values and original frozen pins. The first corrected a duplicate completion-clock keyword after pilot files were closed; the second memoized an invariant validation-plan digest. Raw source/packet/row hashes and canonical tables/renderers are identical before and after. No numerical logic or formatting repair was made. The late global source failure is retained, not repaired. [Repair1 replay](../results/delay_window_text_20261031/NO_VALUE_FIX1_REPLAY.json), [repair2 replay](../results/delay_window_text_20261031/NO_VALUE_FIX2_REPLAY.json).')
 # Replace the proposal list with the cheap next work implied by the census.
 t=t.split('Unbuilt agent-only ideas, ranked by cheapness times plausibility:')[0]
 ideas=[dict(rank=1,task='On saved sources only, localize the BACK-induced component mergers and derive which added equality joins the five-copy classes; enforce the global versus site-scoped no24 distinction explicitly.',minutes=20,plausibility=.85,score=2.55),dict(rank=2,task='Prove whether the frozen BACK equality graph itself forces large detected components before any key draw, using saved source and passage geometry.',minutes=30,plausibility=.75,score=1.5),dict(rank=3,task='Design a source-only rejection wrapper satisfying the global no24 condition and quantify its rejection/likelihood cost on fresh public-text plants, under new owner direction.',minutes=45,plausibility=.6,score=.8)]
 save('UNBUILT_IDEAS.json',ideas)
 t+='Unbuilt agent-only ideas, ranked by cheapness times plausibility:\n\n'+'\n'.join(str(x['rank'])+'. '+x['task']+' ('+str(x['minutes'])+' minutes; subjective plausibility '+str(x['plausibility'])+'; score '+str(x['score'])+').'for x in ideas)+'\n\nNEXT: '+ideas[0]['task']+'\n';p.write_text(t)
 r=D/'REPRODUCE.md';s=r.read_text().replace('authenticates the one allowed no-value repair','authenticates both allowed no-value repairs (the completion-clock call and cached invariant validation-plan hash)')
 s+='\nThe first full validator stops on the binding global no24 check. Preserve that failure. `source_audit772.py` enumerates every offending source without changing any data. `remaining_validation772.py` finishes all other checks under the pinned759 site-scoped rule and writes PINNED_SCOPE_VALIDATION, explicitly not an overall pass. `verify772.py run` independently checks all added ties and exact cycles. Only after these complete, `disposition772.py finalize` sets the sealed source_failed ledger bit, uses the frozen actual finalizer to select NO_SOURCE, and rechecks serialized state, counts and renderer. MAIN_TABLES.json retains every measured row; SOURCE_DISPOSITION.json records the admission failure. No source-law repair or redraw is authorized or made.\n';r.write_text(s)
 # Keep the shared summary honest and plainly worded.
 q=ROOT/'notes/IDEAS.md';s=q.read_text();first,rest=s.split('\n\n',1)
 first='\n'.join(['On October 31, I tested whether three extra matching letters restore copied groups in simulated messages.','The earlier counts were confirmed, but the saved examples did not support the proposed explanation of the losses.','The corrected machine kept the required copied groups in none of 4,096 new trials, and final checking found 15 sources that broke the requested source rule.','The copied groups instead merged into larger groups, so the failed source check prevents a controlled comparison.','No readable Eye text appeared, and the next useful task is to explain those mergers using the saved simulations.'])
 rest=rest.replace('PASS;BACK0 eight object replays;all sources and original/null physical checks;16balanced per primary;8full seed trials;all ten labels;no Eye fit or gate credit.','SOURCE_FAILED;BACK0 eight object replays;15global no24 failures retained;physical/null checks,16balanced recounts,8seed trials and10labels pass;no Eye fit or gate credit.')
 q.write_text(first+'\n\n'+rest)
 m=ROOT/'data/research-map.json';data=json.loads(m.read_text(encoding='utf-8-sig'));n=next(x for x in data['nodes']if x['id']=='fingerprint-catalogue');n['observed']+=' Final source audit:15 sources violate the required global no24 condition while passing759’s narrower site-touching rule; source_failed is sealed true and the frozen verdict is NO_SOURCE. Raw census retained; no source repair, redraw or admission claim.';m.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 checkpoint('delivery_source_qualifications')

if __name__=='__main__':globals()[sys.argv[1]]()
