print('799_ORDER_CORRECTION_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
from pipeline799 import roundtrip,render,parse
from validate799 import validate_row
clock('stage5_before_order_audit_correction')
# Preserve all earlier assertions verbatim. This is a protocol correction, not a late passing control.
prior=D/'generated/pre_order_correction';prior.mkdir()
for name in ['FINAL_INPUT.json','FINAL_LABEL.json','ROW.md','VALIDATION.json']:(prior/name).write_bytes((D/name).read_bytes())
save('CONTROL_ORDER_AUDIT.json',dict(passing=False,label='CONTROL_ORDER_MISSED',required_control='Actual constructor-derived counts must traverse JSON/finalizer/renderer/number parser/separate validator before pilot',pre_pilot_observation='controls799.py checks physical/CNF data, then uses independent fixture counts 877/17/860 for the reporting chain; no linked actual-count report is exercised',first_actual_integrated_chain='closeout799.py after pilot release',earlier_self_assessments_preserved=True,late_check_does_not_cure=True,scientific_mismatches=0,scope='descriptive finite comparisons remain recorded; no protocol/equivalence/due-cadence credit'))
summary=read('PILOT_FINITE_SUMMARY.json')
report=read('FINAL_INPUT.json');report['order']=False
result=roundtrip(report);assert validate_row(report,result) and result['label']=='CONTROL_ORDER_MISSED'
# Two empty metadata rebuilds verify corrected reporting without rerunning or repairing science.
rebuilt=[]
for i in (1,2):
 root=D/'generated'/('corrected_report'+str(i));root.mkdir()
 recount=[]
 for row in summary:
  source=D/'generated/empty_rebuild1'/(row['cell']+'.jsonl');records=[json.loads(s) for s in source.read_text().splitlines()]
  assert len(records)==row['patterns']
  assert sum(len(r['named']) for r in records)==row['named_classes']
  assert sum(not r['named'] for r in records)==row['empty']
  recount.append(dict(patterns=len(records),named=sum(len(r['named']) for r in records),empty=sum(not r['named'] for r in records)))
 assert sum(r['patterns'] for r in recount)==report['fibres'] and sum(r['named'] for r in recount)==report['classes'] and sum(r['empty'] for r in recount)==report['empty']
 (root/'FINAL_INPUT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');(root/'ROW.md').write_text(render(report));(root/'FINAL_LABEL.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');validate_row(report,parse((root/'ROW.md').read_text()));rebuilt.append({x.name:sha(x) for x in root.iterdir()})
assert rebuilt[0]==rebuilt[1]
save('FINAL_INPUT.json',report);(D/'ROW.md').write_text(render(report))
save('FINAL_LABEL.json',{**result,'secondary_scope':'INPUT_LIMITED','stage3':'PILOT_TOO_SLOW','full_domain':'NOT_RUN','original795_source':'INPUT_LIMITED_NINE_BODY_ONLY','original795_k1':'INPUT_LIMITED_K2_ASSERTION','due_cadence_credit':False,'recovery_credit':0,'readable_eye_text':False,'proof_tool':'PROOF_TOOL_UNAVAILABLE'})
validation=read('VALIDATION.json');validation.update(whole_label='CONTROL_ORDER_MISSED',required_controls_before_pilot=False,late_required_controls=1,protocol_passed=False,correction='CONTROL_ORDER_AUDIT.json',corrected_reporting_rebuilds=rebuilt,earlier_validation_preserved='generated/pre_order_correction/VALIDATION.json')
save('VALIDATION.json',validation)
# Correct editable delivery records; do not alter sealed implementations or earlier raw receipts.
repo=D.parents[1]
p=repo/'notes/DELAYED_ENCODING_REDTEAM_20261101.md';s=p.read_text();s=s.replace('**INPUT_LIMITED** is the whole-task label; the timing pilot stopped **PILOT_TOO_SLOW**.','**CONTROL_ORDER_MISSED** is the whole-task label; historical coverage is **INPUT_LIMITED** and the timing pilot stopped **PILOT_TOO_SLOW**.')
s=s.replace('The complete required control path preceded the pilot.','The component controls and fixture reporting controls preceded the pilot. Final review found that the required integrated actual-count control did not: the reporting fixtures used877/17/860 rather than counts from the actual constructor/CNF catalogue. The first actual-count JSON/finalizer/renderer/parser/separate-validator chain ran at closeout. This is **CONTROL_ORDER_MISSED**, not retrospectively cured. `CONTROL_ORDER_AUDIT.json` overrides the earlier self-assessments, which remain preserved verbatim.')
s=s.replace('`CONTROLS.json` and `RUNTIME_CONTROLS.json` record the pre-pilot passes and zero required late controls. No post-pilot check repairs a control-order failure.','`CONTROLS.json` and `RUNTIME_CONTROLS.json` preserve the component passes and their original zero-late self-assessment; that self-assessment was incomplete. One required integrated control was late. No post-pilot check repairs this control-order failure.')
s=s.replace('This validates the completed pilot; it does not complete the stopped whole domain or earn the due cadence\'s successful-red-team credit.','These descriptive numerical rebuilds do not cure the late integrated control, complete the stopped whole domain, or earn the due cadence\'s successful-red-team credit. Two additional empty metadata rebuilds reproduce the corrected CONTROL_ORDER_MISSED report without rerunning the science.')
s=s.replace('All serialized tables and report artifacts are byte-identical between rebuilds.','All original serialized tables and report artifacts are byte-identical between rebuilds; their original order=True report is preserved under generated/pre_order_correction and explicitly superseded for protocol status.')
p.write_text(s)
p=repo/'README.md';s=p.read_text().replace('**INPUT_LIMITED; pilot PILOT_TOO_SLOW.**','**CONTROL_ORDER_MISSED; historical scope INPUT_LIMITED; pilot PILOT_TOO_SLOW.**').replace('The full frozen audit was stopped by its timing gate,','The actual-count reporting control was late, the full frozen audit was stopped by its timing gate,');p.write_text(s)
p=repo/'notes/IDEAS.md';s=p.read_text().replace('The full audit stopped because its frozen time forecast failed, while the older encoding cannot cover the smaller source and one-swap cases without changing its rules.','A required reporting control ran late, the frozen time forecast stopped the full audit, and the older encoding cannot cover the reduced source and one-swap cases unchanged.')
s=s.replace('|INPUT_LIMITED; pilot PILOT_TOO_SLOW.32 cells','|CONTROL_ORDER_MISSED; historical INPUT_LIMITED and pilot PILOT_TOO_SLOW.32 cells')
s=s.replace('All eight labels reached, listed mutants rejected,0 required late controls.','All eight labels reached and listed mutants rejected; final review identifies1 late integrated actual-count reporting control, CONTROL_ORDER_MISSED. Earlier zero-late self-assessments preserved and superseded.')
p.write_text(s)
p=repo/'data/research-map.json';o=json.loads(p.read_text());node=next(x for x in o['nodes'] if x['id']=='stateful');node['observed']=node['observed'].replace('Full audit INPUT_LIMITED with PILOT_TOO_SLOW','Primary CONTROL_ORDER_MISSED: required actual-count reporting integration first ran at closeout; historical scope INPUT_LIMITED with PILOT_TOO_SLOW');node['limits']+=' Step799 final control-order review supersedes earlier zero-late self-assessments: component/fixture checks preceded pilot, but the actual-count end-to-end reporting control was late and cannot be retrospectively cured.'
for e in node['evidence']:
 if e['path']=='results/delayed_encoding_redteam_20261101/FINAL_LABEL.json':e['label']='CONTROL_ORDER_MISSED; historical INPUT_LIMITED, pilot PILOT_TOO_SLOW and zero credit'
p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
import runpy
sys.argv=['scripts/build_research_map.py'];runpy.run_path(str(repo/sys.argv[0]),run_name='__main__')
out,err=run(['node','--single-threaded','--v8-pool-size=1','tests/test_research_map.cjs']);save('MAP_CHECK.json',dict(passed=True,node_stdout=out,stderr=err,existing_node='stateful',protocol_label='CONTROL_ORDER_MISSED'));print(out,flush=True)
clock('stage5_order_correction_checkpoint')
