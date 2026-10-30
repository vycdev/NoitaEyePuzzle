"""Compact provenance, bulk manifest, and sealed research handoff."""
from study621 import *
import difflib,importlib.metadata,platform
from fractions import Fraction

def main():
 clock('research_seal_before',delivery=True);checkseal('FREEZE.json')
 auth=json.loads((D/'AUTHENTICATION_621.json').read_text());oldroot='results/action_strength_dose_20261030';tracked=set();diff=[]
 for q in auth['files']:
  p=D/pathlib.Path(q['source']).relative_to(oldroot);tracked.add(p)
  old=subprocess.check_output(['git','show','7640baa0:'+q['source']],cwd=ROOT).decode();new=p.read_text()
  if old!=new:diff.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=q['source'],tofile=str(p.relative_to(ROOT))))
 # New stage/order/power/report/validation implementation has no621 counterpart.
 for p in sorted(list(D.glob('*.py'))+list(D.glob('*.cjs'))):
  if p not in tracked:diff.extend(difflib.unified_diff([],p.read_text().splitlines(True),fromfile='/dev/null',tofile=str(p.relative_to(ROOT))))
 (D/'DIFF_AGAINST_621.patch').write_text(''.join(diff))
 versions={name:importlib.metadata.version(name) for name in ('numpy','scipy','matplotlib')}
 save('ENVIRONMENT.json',dict(python=platform.python_version(),executable=PY,packages=versions,node=subprocess.check_output(['node','--version']).decode().strip(),worker_threads=1,priority=os.getpriority(os.PRIO_PROCESS,0)))
 # Algebraically independent count-tail and joint-difference checks.
 import numpy as np
 from scipy.stats import binom
 powers=json.loads((D/'POWER.json').read_text());checks=[]
 for num,q in zip((9,8,7),[powers['binding']]+powers['report_only']):
  exact=Fraction(sum(math.comb(512,a)*num**a*(64-num)**(512-a) for a in range(56,513)),64**512)
  assert abs(float(exact)-q['count_only_power'])<1e-13
  checks.append(dict(arm_rate=f'{num}/64',count_tail_exact_rational_numerator=str(exact.numerator),count_tail_exact_rational_denominator=str(exact.denominator),count_tail=float(exact)))
 pmf=binom.pmf(np.arange(513),512,51/128);joint=float(np.convolve(pmf,pmf[::-1])[:538].sum())
 assert abs(joint-powers['binding']['joint_condition_power'])<1e-13
 save('POWER_INDEPENDENT_AUDIT.json',dict(status='PASS',exact_integer_count_tails=checks,joint_condition_independent_difference_convolution=joint,agreement_tolerance=1e-13))
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(q['bytes'] for q in files),regeneration='REPRODUCE.md; namespaces632000000+, all settings frozen',historical_inputs_modified=False))
 outputs=[p for p in D.iterdir() if p.is_file() and p.name not in ('RESEARCH_SEAL.json','CLOCK.jsonl')]
 save('RESEARCH_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(outputs)],readable_unknown_text=False,no_Eye_input=True,gate_credit=0,repairs=dict(logic_numerical=0,formatting=0),notes='Plot/cache paths and narrative delivery scripts were completed after the model/solver freeze; original frozen sampler, scoring, finalizer, protocol and theory pass checkseal. No scientific values or decision settings changed.'))
 clock('research_seal_checkpoint',delivery=True)
if __name__=='__main__':main()
