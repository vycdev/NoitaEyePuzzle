"""Pin exact allowlist; replay12 historical plants, no Eye search."""
from form944_common import *
import form944_physical as physical
def main():
 clock('stage0_before'); t=time.monotonic(); head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 write(R/'START.json',dict(start_utc=START.isoformat(),head=head,awake_cap_seconds=12600,machine_cap_seconds=5400,numerical_workers=1,max_processes=2,owned=['scripts/form944_*','results/form_templates_20261102/','notes/FORM_TEMPLATES_20261102.md','notes/pending/step944_IDEAS_ROWS.md'],source_discovery_exception='Initial filename-only rg included results; no scratch, private fixture or answer content was opened through discovery. Subsequent reads use exact allowlists.'))
 files=[ROOT/'scripts'/s for s in ['short_rule_crib923.cpp','short_rule_crib_common.py','short_rule_crib_check.py','short_rule_crib_counter.cpp','b2_crib_rung_common.py','b2_crib_rung_search.py']]
 for rule in RULES[:-1]: files += [ROOT/'results/short_rule_crib_20261102'/f'{s}_{rule}.md' for s in ['GATE923','CRIB_MODE923']]
 files += [ROOT/'results/short_rule_crib_20261102'/s for s in ['PINS.json','BUILD.json','GATE.json','EYE_DECOYS.json']]
 files += [ROOT/'results/b2_crib_rung_20261102'/s for s in ['search919.cpp','check919.cpp','CRIB_MODE.md','GATE.md']]
 files += [ROOT/'results/small_key_solver_20261102'/s for s in ['search898.cpp','checker898.py','independent898.py']]
 files += [ROOT/'results/marathon53_20261102'/s for s in ['small896.py','rebuild896.py']]
 files += [ROOT/'results/small_key_longjob_20261102'/s for s in ['READABILITY_V3.md','readability917.py']]
 files += [ROOT/'results/small_key_gate2_20261102'/s for s in ['nulls904.py','source759_904.cpp','detect759_904.cpp']]
 pins={str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size) for p in files}
 assert sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 sources=[(ROOT/'scripts/form944_engine.cpp','engine.dylib'),(ROOT/'scripts/form944_counter.cpp','counter.dylib'),(ROOT/'results/small_key_gate2_20261102/source759_904.cpp','kernel.dylib'),(ROOT/'results/small_key_gate2_20261102/detect759_904.cpp','detect759.dylib')]
 for p,name in sources: subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/name)],check=True,env=os.environ)
 write(R/'PINS.json',dict(head=head,files=pins,build=[dict(source=str(p.relative_to(ROOT)),source_sha256=sha(p),binary=name,binary_sha256=sha(G/name)) for p,name in sources],b2_commit='e2be5417',framed933_required_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'))
 native=Native(); ref=reference(); rows=[]
 for rule in RULES:
  for A in [27,30]:
   if rule=='B2': p=ROOT/f'results/b2_crib_rung_20261102/generated/gate_sealed_answers/gate_{A}_0_PLANT.json'
   else: p=Path('/Users/vycdev/code/NoitaEyePuzzle')/f'results/short_rule_crib_20261102/generated/gate_answers/{rule}_{A}_0_PLANT.json'
   q=read(p)['packet']; pt=q['plaintext']; k=q['key']; cipher=q['ciphertext']; assert k['A']==A
   own=native.expand(k,rule); original=ref.expand(params(k,rule)); independent=physical.expand(k,rule)
   assert all(own[f]==original[f]==independent[f] for f in own)
   assert encrypt(pt,own)==cipher==physical.physical(pt,k,rule) and native.evaluate(cipher,k,rule)==pt
   kn=[-1]*1027;kn[:6]=pt[0][:6]; z=native.search(cipher,A,rule,kn); assert not z['capped'] and any(h['key']==k and h['plaintext']==pt for h in z['hits'])
   oldbase=ROOT/'results/b2_crib_rung_20261102/generated' if rule=='B2' else Path('/Users/vycdev/code/NoitaEyePuzzle/results/short_rule_crib_20261102/generated')
   oldcase=f'gate_{A}_0_PLANT' if rule=='B2' else f'{rule}_{A}_0_PLANT'; old=read(oldbase/f'gate_outputs/{oldcase}.json')['searches']; old=next(s for s in old if any(h['key']==k for h in s['hits']))
   for f in ['labels','tested_words','count','hits','capped']: assert z[f]==old[f],(rule,A,f)
   rows.append(dict(rule=rule,A=A,pass_exact=True,answer_path=str(p),answer_sha256=sha(p),ciphertext_sha256=digest(cipher),plaintext_sha256=digest(pt),keys=z['count'],tested_words=z['tested_words']))
   print('replay',rule,A,'PASS',flush=True)
 write(R/'REPLAY.json',dict(label='PASS',plants=len(rows),characters=len(rows)*1027,rows=rows,b2_substitution='923 has no B2 plants; two explicitly authorized919 plants replayed instead.'))
 charge('stage0_compile_pins_replay',time.monotonic()-t); clock('stage0_complete',replays=len(rows))
if __name__=='__main__':main()
