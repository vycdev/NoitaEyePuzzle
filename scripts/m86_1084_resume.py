"""Continue after a pre-census Git checkpoint interruption, with no reruns."""
from m86_1084_common import *
import m86_1084_filler as f
def rank_eye():
 m='RANK7';clock('stage3_resume_before');access=R/f'FILLER_{m}_EYE_ACCESS1084.json';assert read(access)['parent_calls']==0;assert not(R/f'FILLER_{m}_EYE_CLASS_SEAL1084.json').exists();ns=f.context();calls=[json.loads(l)for l in(f.FG/'calls.jsonl').read_text().splitlines()];assert not any(z['label'].startswith('eye_RANK7_')for z in calls)
 write(R/'RESUME1084.json',dict(reason='Transient Git index.lock rejected the checkpoint commit after null input generation and before any Eye null/parent call. Lock absent at next inspection; no lock removed or other process inspected/intervened.',settings_unchanged=True,wrapper_unchanged=sha(ROOT/'scripts/m86_1084_filler.py')==read(R/'FILLER_FREEZE1084.json')['wrapper']['sha256'],all_existing_scientific_inputs_preserved=True,parent_calls_before=0,delivery_change='Common checkpoint retries only transient index.lock errors with a5second wait,6attempt maximum; no model, source, solver, selector, native cap or success rule changed.'))
 checkpoint('resume interrupted checkpoint preserving sealed RANK7 null inputs');pushed(R/f'FILLER_{m}_EYE_NULL_INPUT_SEAL1084.json');rows=read(R/f'FILLER_{m}_EYE_NULL_INPUT_SEAL1084.json')['rows']
 for row in rows:
  assert sha(ROOT/row['input']['path'])==row['input']['sha256'];o,c=ns['solve'](m,read(ROOT/row['input']['path'])['ciphertext'],f'eye_{m}_null{row["i"]}');row['call']=c
 write(R/f'FILLER_{m}_EYE_NULL_OUTPUT_SEAL1084.json',dict(rows=rows));checkpoint('RANK7 resumed null outputs before sole parent')
 if not all(z['call']['status']=='EMPTY'for z in rows):write(R/f'FILLER_{m}_EYE1084.json',dict(verdict='NULL_NONEMPTY_OR_UNRESOLVED',parent_calls=0));return
 # Reuse the exact already authorized933packet, with the same framing/hash.
 from m86_1084_eye import load_eye
 ct,p=load_eye();o,c=ns['solve'](m,ct,f'eye_{m}_parent');write(R/f'FILLER_{m}_EYE_CLASS_SEAL1084.json',dict(call=c,before_readout=True));write(access,dict(parent_calls=1,status='SEALED',packet=p));checkpoint('seal sole resumed RANK7 Eye set before readout');review=[]
 for z in o['classes']:
  pt=ns['decode'](m,ct,z['solution']);text=[''.join(ABC[a]for a in row)for row in pt];review.append(text);print('SEALED LEGAL EYE FILLER',m,canon(text),flush=True)
 rp=f.FG/f'outputs/eye_{m}_readout.json';write(rp,dict(texts=review));write(R/f'FILLER_{m}_EYE1084.json',dict(verdict='EYE_EMPTY'if o['status']=='EMPTY'else'UNRESOLVED_EYE'if o['status']=='UNRESOLVED'else'LEGAL_CLASSES',classes=len(review),call=c,parent_calls=1,review=pin(rp)));clock('stage3_eye_complete',model=m,status=o['status'],classes=len(review));checkpoint('resumed RANK7 sole Eye result '+o['status'])
 if review:raise SystemExit('LEGAL_CLASS_REVIEW_REQUIRED: stop stages and inspect sealed text')
def main():
 rank_eye();rows=[dict(model='RANK7',pilot=read(R/'FILLER_RANK7_pilot_GRADE1084.json')['successes'],pilot_passed=True,gate=read(R/'FILLER_RANK7_gate_GRADE1084.json')['successes'],gate_passed=True,eye=read(R/'FILLER_RANK7_EYE1084.json')['verdict'])];write(R/'FILLER_STATUS1084.json',dict(rows=rows));m='FOLD11';row=dict(model=m)
 for phase in ['pilot','gate']:
  for action in ['generate','run','grade']:subprocess.run([PY,str(ROOT/'scripts/m86_1084_filler.py'),action,m,phase],check=True)
  gr=read(R/f'FILLER_{m}_{phase}_GRADE1084.json');row[phase]=gr['successes'];row[phase+'_passed']=gr['passed']
  if not gr['passed']:break
 if row.get('gate_passed'):f.eye(m);row['eye']=read(R/f'FILLER_{m}_EYE1084.json')['verdict']
 rows.append(row);write(R/'FILLER_STATUS1084.json',dict(rows=rows));clock('stage3_complete');checkpoint('fact-conditioned RANK7 FOLD11 complete after checkpoint-only resume')
if __name__=='__main__':main()
