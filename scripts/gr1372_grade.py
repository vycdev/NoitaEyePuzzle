"""Post-pushed-seal frozen BANK2 practice-gate grading. No solver calls."""
import os,sys
sys.dont_write_bytecode=True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
 os.environ[name]='1'
import ast,collections,math
from gr1372_prepare import *
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def main():
 clock('stage1_grade_before');seal=read(R/'SEAL.json')
 # Both local commit and remote ancestry must contain the exact seal bytes.
 revision=subprocess.check_output(['git','log','-1','--format=%H','--',str((R/'SEAL.json').relative_to(ROOT))],text=True).strip()
 remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]
 assert subprocess.run(['git','merge-base','--is-ancestor',revision,remote]).returncode==0,'SEAL_NOT_PUSHED'
 assert subprocess.check_output(['git','show',revision+':'+str((R/'SEAL.json').relative_to(ROOT))])==(R/'SEAL.json').read_bytes()
 for row in seal['rows']:check(ROOT/row['output']['path'],row['output'])
 import numpy as np
 ns=dict(np=np,Path=Path)
 defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'},ns)
 defs(ROOT/'scripts/tq1283_replay.py',{'physical'},ns)
 handoff=read(ROOT/'results/bank2_1358_20261117/FRESH_HANDOFF.json')
 frozen=read(ROOT/'results/bank2_1358_20261117/FRESH_FREEZE.json')
 check(ROOT/frozen['key_generator']['path'],frozen['key_generator'])
 # Rebuild the exact frozen English A27v3 table in this task's own generated area.
 old=read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
 check(ROOT/old['rule_source']['path'],old['rule_source'])
 for rec in old['training']:
  src=JOB/'generated/b2_1358/books'/Path(rec['path']).name;check(src,rec)
  dst=G/'books'/src.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 rn=dict(np=np,Path=Path,G=G,ROOT=ROOT,collections=collections,math=math,ABC='abcdefghijklmnopqrstuvwxyz ',_MODEL=None)
 defs(ROOT/'scripts/fs1076_readability.py',{'model'},rn)
 defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},rn)
 rn['model']();check(G/'lm27.npy',old['table'])
 rows=[];null=None
 for case in handoff['cases']:
  tag=case['tag'];entry=next(r for r in seal['rows'] if r['tag']==tag)
  if entry['status']!='done':rows.append(dict(tag=tag,pass_rule=False,status='not_run'));continue
  p=read(JOB/'generated/b2_1358/inputs'/f'{tag}.json');check(JOB/'generated/b2_1358/inputs'/f'{tag}.json',case['input'])
  o=read(ROOT/entry['output']['path']);pt=o['plaintext'];key=o['key']
  shape=len(pt)==9 and all(len(x)==len(y) for x,y in zip(pt,p['ciphertext'])) and sum(map(len,pt))==1027
  legal=bool(ns['legal'](key,29,27));cert=bool(shape and ns['certificate'](p,key,pt))
  physical=bool(shape and legal and ns['physical'](pt,key,29)==p['ciphertext'])
  inverse=bool(shape and legal and ns['decrypt'](p['ciphertext'],key,29)==pt)
  assert cert==bool(physical and inverse and all(a is None or a==b for cr,rr in zip(p['crib'],pt) for a,b in zip(cr,rr)))
  f=rn['features'](pt);g=rn['independent_features'](pt)
  assert all(abs(f[k]-g[k])<1e-7 for k in f)
  report=dict(tag=tag,legal=legal,certified=cert,all_nine_exact_reencrypt=physical,inverse_exact=inverse,wall_seconds=entry['wall_seconds'],output=entry['output'],A27v3=f)
  if tag=='gate_null':
   null=dict(**report,clean=bool(not cert and not f['accepted_v3']),accepted=bool(cert or f['accepted_v3']));continue
  answerpath=Path(case['answer_origin_absolute']);check(answerpath,case['answer_seal'])
  with (R/'ANSWER_OPEN.jsonl').open('a') as fd:fd.write(json.dumps(dict(utc=utc(),tag=tag,seal_revision=revision,answer=case['answer_seal']))+'\n')
  answer=read(answerpath)
  planted=ns['certificate'](p,answer['key'],answer['plaintext']) and ns['physical'](answer['plaintext'],answer['key'],29)==p['ciphertext']
  assert planted
  correct=sum(a==b for aa,bb in zip(answer['plaintext'],pt) for a,b in zip(aa,bb))
  equivalent=bool(planted and cert and physical and inverse)
  report.update(correct=correct,total=1027,accuracy=correct/1027,residual_characters=1027-correct,planted_legal_and_exact=bool(planted),all_residuals_ciphertext_equivalent=equivalent,at_least_98=correct>=1007,accepted=bool(correct>=1007 and equivalent),pass_rule=bool(correct>=1007 and equivalent))
  rows.append(report)
 passes=sum(r['pass_rule'] for r in rows);missing=4-len(rows)
 verdict='PASS' if passes>=3 and null and null['clean'] else 'FAIL' if passes+missing<=2 or (null and not null['clean']) else 'INCOMPLETE'
 write(R/'VERDICT.json',dict(utc=utc(),verdict=verdict,passing_plants=passes,plants=rows,null=null,seal_revision=revision,gate='>=1007/1027,all residuals equivalent,legal all-nine exact certificate,>=3/4 and clean frozen null',practice_scope='L1249 29-card,385/1027 known,readers supplied,names and moves unknown',Eye_run_authorized=False,tracked_frontier='3/8 known fresh gate PASS' if verdict=='PASS' else '50% known sealed fresh PASS remains frontier;3/8 known fresh BANK2 FAIL',clock=clock('stage1_grade_complete')))
 print(json.dumps(dict(verdict=verdict,passing=passes,plants=[dict(tag=r['tag'],correct=r.get('correct'),certified=r.get('certified'),accepted=r.get('accepted')) for r in rows],null=null)))
if __name__=='__main__':main()
