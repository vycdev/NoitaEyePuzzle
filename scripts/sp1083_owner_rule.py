"""Literal owner-rule evaluation; retain every frozen stricter census grade.
A complete class census is not needed to prove ciphertext equivalence: two
legal full keys are constructive witnesses. Enumeration status stays unchanged.
Any additional Eye authorization requires a newly frozen fresh gate.
"""
from sp1083_common import *
import sp1083_campaign as campaign
from sp1083_recount import literal,legal
from sp1083_source import ALPHABETS

def evaluate(arm,kind,co):
 t=campaign.tag(arm,kind);ins=R/f'{t}_{co}_INPUT_SEAL1083.json';seal=R/f'{t}_{co}_OUTPUT_SEAL1083.json';legacy=R/f'{t}_{co}_GRADE1083.json';dest=R/f'{t}_{co}_OWNER_GRADE1083.json'
 if not legacy.exists():return None
 pushed(seal);data=read(ins);calls=read(seal)['calls'];old=read(legacy);rows=[];A=len(ALPHABETS[kind])
 for case,prior in zip(data['cases'],old['rows']):
  pc=next(v for v in calls if v['i']==case['i']and v['kind']=='plant');assert sha(ROOT/pc['selection']['path'])==pc['selection']['sha256'];w=read(ROOT/pc['selection']['path'])['selected'];answer=read(ROOT/case['answer']['path']);truth=answer['plaintext'];ct=read(ROOT/case['plant']['path'])['ciphertext'];legal(answer['witness'],arm,A=A);assert all(0<=a<A for r in truth for a in r);trueen=literal(answer['witness'],truth)==ct;assert trueen;correct=0;reen=False;valid=False;res=[]
  if w:
   legal(w,arm,A=A);assert all(0<=a<A for r in w['text']for a in r);reen=literal(w,w['text'])==ct;valid=reen;correct=sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s));res=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(truth,w['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]
  cert=bool(w)and valid and trueen;exact=correct==sum(L);unique_requirement=exact or(cert and bool(res));success=cert and correct>=.98*sum(L)and unique_requirement
  row=dict(prior);row.update(success=success,correct=correct,residuals_certified=cert,residuals=res if cert else[],selected_reencrypts=reen,planted_reencrypts=trueen,original_stricter_census_success=prior['success'],owner_unique_requirement_satisfied=bool(unique_requirement),equivalence_proof='Exact text, or distinct planted and recovered plaintexts each with a legal full key producing the same full nine-body ciphertext. In the latter case nonuniqueness is constructively proved; no complete enumeration premise is needed.'if cert else None);rows.append(row)
 ns=[v['call']for v in calls if v['kind']!='plant'];em=sum(v['saved_classes']>0 for v in ns);un=sum(v['status']!='COMPLETE'for v in ns);passed=sum(v['success']for v in rows)>=3 and em==0 and un==0
 result=dict(old);result.update(rows=rows,successes=sum(v['success']for v in rows),passed=passed,verdict='NULL_LOOSE'if em>=2 else'PASS'if passed else'UNRESOLVED'if any(v['status']!='COMPLETE'for v in rows)or un else'OWNER_GATE_FAIL',original_stricter_grade=pin(legacy),success_rule=pin(R/'OWNER_RULE_CLARIFICATION1083.json'),does_not_relabel_incomplete_censuses=True,no_additional_eye_authorization_from_regrading_old_cases=True);write(dest,result);return result

def freeze():
 clock('owner_rule_evaluation_clarification_before_new_gates');write(R/'OWNER_RULE_CLARIFICATION1083.json',dict(owner_rule_frozen_before_original_plants=read(R/'PINS1083.json')['owner_rule'],correction='The inherited implementation additionally required a COMPLETE plant census and true-class membership in its saved set. Those are stronger than the owner criterion. A sealed selected legal key and the independently legal planted key prove full ciphertext equivalence directly. If their plaintexts differ, those two witnesses also prove that the plaintext class is nontrivial. If they agree, exact recovery meets the unique-plaintext clause. Incomplete enumeration counts and true-class ranks remain UNKNOWN.',preservation='Original frozen scripts, input/output/selection seals and all stricter GRADE files remain unchanged. Separate OWNER_GRADE files evaluate the literal owner rule. No additional Eye authorization relies solely on posthoc evaluation of old plants.',new_gate_policy='An arm without an Eye run whose pilot meets the literal owner rule must pass a newly frozen 4case gate (one matched null/case) before any additional Eye run. Freeze exact model/framing/solver/budget/selector/nulls/owner rule before those plants. No estimator, language score, null, source law or search setting changes.',files=[pin(ROOT/'scripts/sp1083_owner_rule.py'),pin(ROOT/'scripts/sp1083_recount.py')],unchanged_frozen_campaign=pin(ROOT/'scripts/sp1083_campaign.py'),new_gate_seed='Original wide combinationbase1083400000+100000*comboindex, plus20000+i; sourcebooks newly allocated from untouched reserved English/Finnish IDs.',cap_seconds=300,storage_classes=65536));checkpoint('clarify literal owner equivalence rule while preserving stricter grades')

def make_fresh_gate(arm,kind):
 clock('owner_fresh_gate_before',arm=arm,kind=kind);t=campaign.tag(arm,kind);fp=R/f'{t}_OWNER_GATE_FREEZE1083.json';write(fp,dict(before_new_gate_plants=True,model_and_settings=pin(R/'WIDE_ALPHABETS_FREEZE1083.json'),success_rule=pin(R/'OWNER_RULE_CLARIFICATION1083.json'),owner_rule=read(R/'PINS1083.json')['owner_rule'],arm=arm,kind=kind,cohort='gate_owner',plants=4,nulls=4,source='First4new eligible public books from unchanged reserved pools; no source/key/outcome redraw. Same SOURCE_JOIN_FREEZE1079.',seed_base=1083400000+100000*campaign.COMBOS.index((arm,kind))+20000,files=[pin(ROOT/'scripts/sp1083_owner_rule.py')],budget=dict(seconds=300,classes=65536),selector=pin(R/f'SELECTOR_{kind}_FREEZE1083.json'),nulls_law='Unchanged frozen block law, all83generating-table reset conflicts and whole-family two-edge parent exclusion.',solver=pin(G/'fixed'),owner_gate='Atleast3/4>=98%withlegalfullciphertext-equivalencewitnesses;all4nullscompleteempty. IncompleteplantcensusesremainUNKNOWN.'));checkpoint(f'{t}freeze new independent owner-rule gate');pushed(fp)
 # Only the cohort seed changes, prospectively frozen above. Preserve the
 # original generator and stricter grading output as a separate receipt.
 node=next(n for n in ast.parse((ROOT/'scripts/sp1083_campaign.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='prepare');src=ast.unparse(node);old="10000 if co == 'gate' else 0";assert old in src;src=src.replace(old,"20000 if co == 'gate_owner' else 10000 if co == 'gate' else 0")
 namespace=dict(campaign.__dict__);exec(compile(src,'fresh_owner_gate_generator1083','exec'),namespace);original=campaign.prepare;campaign.prepare=namespace['prepare']
 try:campaign.cohort(arm,kind,'gate_owner')
 finally:campaign.prepare=original
 result=evaluate(arm,kind,'gate_owner');checkpoint(f'{t}literal owner fresh gate {result["verdict"]}');return result

def eye(arm,kind):
 # Same single-use Eye implementation, changing only the gate-receipt lookup.
 node=next(n for n in ast.parse((ROOT/'scripts/sp1083_campaign.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='eye');src=ast.unparse(node);old="{t}_gate_GRADE1083.json";assert old in src;src=src.replace(old,'{t}_gate_owner_OWNER_GRADE1083.json');ns=dict(campaign.__dict__);exec(compile(src,'owner_gate_eye1083','exec'),ns);ns['eye'](arm,kind)

def main():
 if not(R/'OWNER_RULE_CLARIFICATION1083.json').exists():freeze()
 else:pushed(R/'OWNER_RULE_CLARIFICATION1083.json')
 summaries=[]
 for arm in ['H27','C82']:summaries.append(evaluate(arm,'A27','pilot'))
 for arm,kind in campaign.COMBOS:
  p=evaluate(arm,kind,'pilot');g=evaluate(arm,kind,'gate');summaries.extend(v for v in [p,g]if v)
 checkpoint('evaluate unchanged sealed outputs under the pinned owner rule')
 for arm,kind in campaign.COMBOS:
  t=campaign.tag(arm,kind)
  if(R/f'{t}_EYE_ACCESS1083.json').exists():continue
  p=read(R/f'{t}_pilot_OWNER_GRADE1083.json')
  if not p['passed']:continue
  if clock('owner_extra_gate_eligibility',arm=arm,kind=kind)>=9900:
   write(R/f'{t}_OWNER_GATE_SKIP1083.json',dict(reason='New gate notstartedby2:45; no additionalEyeauthorization'));continue
  g=make_fresh_gate(arm,kind)
  if g['passed']:eye(arm,kind)
 write(R/'OWNER_RULE_STATUS1083.json',dict(completed=True,all_old_stricter_grades_preserved=True,additional_Eye_runs_only_after_newly_frozen_fresh_gates=True));clock('owner_rule_work_complete');checkpoint('complete literal owner-rule gates and authorized single Eye runs')
if __name__=='__main__':main()
