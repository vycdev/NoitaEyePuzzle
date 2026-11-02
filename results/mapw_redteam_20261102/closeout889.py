"""Closeout after the mandatory FAILED_CONTROL stop; no original code imported."""
import ast,datetime,hashlib,json,pathlib,time,traceback
import rebuild889 as r
import controls889 as c
P=pathlib.Path(__file__).resolve().parent
START=datetime.datetime(2026,11,2,9,28,54,tzinfo=datetime.timezone.utc)
def write(name,d): (P/name).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed_s=(now-START).total_seconds(),**kw))+'\n')
clock('stage1_FAILED_CONTROL_closeout_before')
# Reconstruct deterministic hand controls whose values were computed before the exception.
# This receipt reconstruction does not reopen a benchmark or alter the stopped build.
module=ast.parse((P/'controls889.py').read_text());fun=next(x for x in module.body if isinstance(x,ast.FunctionDef) and x.name=='run')
assign=next(x for x in fun.body if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='cases' for y in x.targets))
cases=eval(compile(ast.Expression(assign.value), '<own finite hand-control cases>', 'eval'), {'__builtins__':{}});rows=[]
for name,spec,expected,event in cases:
 m,w=r.count(c.plant(spec))
 rows.append({'name':name,'expected':expected,'expected_MAPW':event,'actual':m,'MAPW':r.passes(m),'value_check_pass':all(m[k]==v for k,v in expected.items()) and r.passes(m)==event,'receipt_reconstruction':True})
# The first four mutations were calculated before the exception, but never reached
# the end-of-harness final-label loop. Do not count them as delivered fault controls.
faults=[{'name':name,'status':'NOT_COMPLETED_THROUGH_FINAL_LABEL','reason':'harness terminated before final-label loop'} for name in ['off_by_one_window','unmerged_windows','confinement_ignored','wrong_R_band']]
faults.append({'name':'null_keeps_alignment','status':'NOT_RUN','reason':'source framing failed before null construction'})
# Forensic replay only of the same failed public-source seed. Capture the exact
# proposal that reaches the already-observed cap; no alternative model is tried.
captured={};original_frame=r.opening_frame
def capture(suffixes,words,rng):
 try:return original_frame(suffixes,words,rng)
 except RuntimeError:
  captured['suffixes']=suffixes
  raise
r.opening_frame=capture
try:r.generate('C1',0,'controls',r.Books())
except RuntimeError:pass
finally:r.opening_frame=original_frame
heads=[s[0] for s in captured['suffixes']]
pairs=[{'a':a,'b':b,'fork':n,'fixed_suffix_first_char':heads[a]} for a,b,n in r.TREE if r.PREFIX[a]==n and r.PREFIX[b]==n and heads[a]==heads[b]]
write('CONTROLS.json',{'final_label':'FAILED_CONTROL','pass':False,'qualifying_control_suite_completed':False,'baseline_receipt_reconstruction':rows,'hand_text_value_checks':sum(x['value_check_pass'] for x in rows),'hand_text_total':len(rows),'faults':faults,'failure':{'stage':'stage1','exception':'RuntimeError: opening framing cap','cap':10000,'source':'C1','index':0,'seed_namespace':'889|controls|C1|0','seed':r.seed(889,'controls','C1',0),'suffix_heads':heads,'impossible_exact_fork_pairs':pairs,'diagnosis':'Suffixes are frozen before opening segments are retried. Equal suffix initial characters at a fork where both suffixes start make exact common-prefix length impossible. Prefix-only retries cannot fix this.','replay_scope':'Forensic replay of same failed seed and exact capped proposal, no alternate model, no control pass credited'},'stopping_rule':'If controls fail, stop with FAILED_CONTROL.','final_consumer':r.final_label({},controls=False),'original_implementations_opened':False})
write('generated/failed_source_diagnostic.json',captured)
reason='Owner control gate forbids stage 2 and all dependent stages after stage-1 framing control failure.'
for filename,stage in [('SAVED_SEED_COMPARE.json',2),('PILOT.json',3),('MAIN_TABLES.json',4),('SENSITIVITY.json',5),('RECOUNT.json',4)]:
 write(filename,{'status':'NOT_RUN','stage':stage,'reason':reason,'Part_A':'FAILED_CONTROL','Part_B':'NOT_GRADED','fresh_counts':None,'no_missing_input_claim':True})
(P/'DIVERGENCES.md').write_text('# Reconciliation not entered\n\nThe stage-one source framing control capped before the suite completed. The owner\nrequires a FAILED_CONTROL stop. No 871/875 generator, counter, native detector or\nindependent observer code was opened or run; therefore no implementation divergence\nlist or code-departs-from-prose finding is claimed.\n\nThe failure is in this rebuild: suffix initial characters are fixed before the\nopening-only retry loop, which cannot repair coincident suffix initials at an\nexact fork. This is a control failure, not evidence against the original laws.\n')
clock('stage1_FAILED_CONTROL_checkpoint',label='FAILED_CONTROL',stages_2_to_5='NOT_RUN')
for stage in [2,3,4,5]:clock(f'stage{stage}_not_entered',reason=reason)
manifest=[]
for name in ['rebuild889.py','controls889.py','PROSE_READINGS.md','generated/failed_source_diagnostic.json']:
 p=P/name;b=p.read_bytes();manifest.append({'path':str(p.relative_to(pathlib.Path.cwd())),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
write('STAGE1_PINS.json',{'description':'Unchanged failed prose build and pre-reconciliation readings; pins created during FAILED_CONTROL closeout, not a claim of pre-run cryptographic sealing.','files':manifest})
print(json.dumps({'label':'FAILED_CONTROL','hand_value_checks':[sum(x['value_check_pass'] for x in rows),len(rows)],'bad_hand_checks':[x['name'] for x in rows if not x['value_check_pass']],'impossible_pairs':pairs,'elapsed_s':time.time()-START.timestamp()}))
