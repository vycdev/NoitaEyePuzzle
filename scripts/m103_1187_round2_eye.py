"""Prospectively authorized leftover(a) for measured second-round designs.

Uses the one already imported packet cache, never the original public source.
Only exact naming-hidden legality is computed, with the same12fixedcontrols.
"""
from m103_1187_round2 import *
from m103_1187_stage4 import compare
from m103_1187_independent import encrypt as independent_encrypt
from concurrent.futures import ThreadPoolExecutor

def one(name,row,out):
 ct=read(ROOT/row['input']['path'])['ciphertext'];r=decode(name,ct);h=r['first_death_cell'];lo=r['survival_through'];hi=h
 if r['status']=='SAT':
  for w in r['witnesses']:assert independent_encrypt(name,w['key'],w['plaintext'])==ct
 else:
  yes=decode(name,prefix(ct,h-1));no=decode(name,prefix(ct,h));assert yes['status']=='SAT' and no['status']=='UNSAT';w=yes['witnesses'][-1];assert independent_encrypt(name,w['key'],w['plaintext'])==prefix(ct,h-1);r['boundary_witness']=w
 trace=[dict(status=r['status'],horizon=1027,cap=60,independent_scalar_replay=True)]
 if r['status']=='SAT':
  from m103_1187_readability import score
  trace[0]['certification']=dict(readable=score(r['witnesses'][-1]['plaintext'])['accepted_v3'])
 rr=dict(name=name,kind=row['kind'],case=row['case'],lo=lo,hi=hi,exact=True,first_death=h,trace=trace,implied_horizons={str(d):'SAT' if h is None or d<h else 'UNSAT' for d in (98,255,512,1027)},input=row['input'],legal_result=r,decode=False,language_off=True)
 write(out,rr)

def main():
 clock('stage4_conditional_leftover_return');f=read(R/'FREEZE1187.json');assert f['conditional_second_round']['authorized'];assert read(R/'FREEZE_PUSH_RECEIPT1187.json')['pushed'];assert not (R/'EYE_ROUND2_1187.json').exists()
 for pinrow in f['conditional_second_round']['code']:
  assert pin(pinrow['path'])['sha256']==pinrow['sha256'],pinrow['path']
 names=[r['name'] for r in read(R/'ROUND2_1187.json')['rows'] if r['A1']['verdict']=='WITNESS' and r['A2']['verdict']=='PASS' and r['A2c']['verdict']=='PASS' and r['A3']['verdict'] in ('RIGID','FLEXIBLE')]
 if not names:write(R/'EYE_ROUND2_1187.json',dict(names=[],comparisons=[],Eye_imports_added=0,reason='Noqualifyingresolvedsecond-rounddesign'));return
 added_import=0
 if not (R/'EYE_IMPORT1187.json').exists():
  from m103_1187_stage4 import prepare
  prepare();added_import=1
 inputs=read(R/'EYE_CONTROL_SEAL1187.json')['rows'];jobs=[(n,row) for n in names for row in inputs]
 def work(job):
  name,row=job;tag=f"eye_round2_{name}_{row['kind']}{row['case']}";ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,row=row));cr=child('scripts/m103_1187_round2_eye.py',['one',ip,op],60,tag);assert op.exists() and cr['reason']=='EXIT',cr;return read(op)
 with ThreadPoolExecutor(max_workers=2) as pool:cases=list(pool.map(work,jobs))
 summary=[compare(cases,n) for n in names];write(R/'EYE_ROUND2_1187.json',dict(names=names,comparisons=summary,Eye_imports_added=added_import,original_cache_reused=not bool(added_import),keys_independently_reencrypted=True,scope='Frozenconditionalleftover(a),exact6806affinenamingsonly;rigidmatchingnulldeathsareuninformative.'))
 write(R/'EYE_ROUND2_PAYLOAD_PINS1187.json',dict(files=[pin(p) for folder in ('inputs','outputs','logs') for p in sorted((G/folder).glob('eye*')) if p.is_file()],hashed_inside_Stage4_return=True,imports_added=0))
 clock('stage4_conditional_leftover_complete');checkpoint('leftover exact Eye first-death ranks for every qualifying second-round resolved engine')
if __name__=='__main__':
 if len(sys.argv)>1:
  x=read(sys.argv[2]);one(x['name'],x['row'],Path(sys.argv[3]))
 else:main()
