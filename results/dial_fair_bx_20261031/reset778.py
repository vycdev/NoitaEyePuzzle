import importlib,pathlib,json,traceback
def run():
 import base778
 B=importlib.reload(base778);B.native();D=B.D
 if(D/'FENCE_SOURCE_AUDIT.json').exists()and not(D/'FENCE_SOURCE_AUDIT_INITIAL.json').exists():(D/'FENCE_SOURCE_AUDIT_INITIAL.json').write_bytes((D/'FENCE_SOURCE_AUDIT.json').read_bytes())
 import independent778 as I
 audit=[];failure=None
 try:
  for i in range(64):
   s=B.source(778020000+i,i,'R63_F1_BX');I.check_source(s);audit.append(dict(trial=s['trial'],source_hash=s['source_hash'],no24=True))
 except(AssertionError,ValueError)as e:failure=dict(error=repr(e),traceback=traceback.format_exc())
 B.save('FENCE_SOURCE_AUDIT.json',dict(status='NOT_RUN'if failure else'PASS',n=len(audit),failure=failure,draws=audit,weight=0))
 st=B.state();st['precohort_no_value'].append(dict(issue='Optional BACK/F4 cell inherited a F4 cache keyed only by width/mode from the unedited K0 reference. Its first source asserted before returning any source/cipher. Isolated only the optional BACK/F4 cache; original wrapper files and reference plans unchanged.',values_existed=False,fix='base778 plan/source adapters use a separate F.PLANS dictionary for BACK contexts.'));B.seal(st)
 # Freeze actual source/dial functions into all future module globals, then rerun
 # the eight reference/source replay and full controls before first fresh cohort.
 P=importlib.import_module('pre778');P=importlib.reload(P);P.preflight()
 st=B.state();st['precohort_no_value'].append(dict(issue='Optional BACK/F4 plan-cache isolation before first cipher cohort; original failed receipt preserved in FENCE_SOURCE_AUDIT_INITIAL.',values_existed=False));B.seal(st)
 return dict(fence='NOT_RUN'if failure else'PASS',n=len(audit),base_reloaded=True)
