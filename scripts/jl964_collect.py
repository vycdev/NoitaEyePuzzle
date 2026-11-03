"""Independent948-checker collection. Does not import the production solver."""
import os,sys,json,hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'results/joint_long_964_20261103'
def rd(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def checker():
 spec=importlib.util.spec_from_file_location('jl964_checker948',ROOT/'scripts/jlp948_independent.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m.load()
def certify(p,z,answer,null=False):
 if z['status']!='SAT':return dict(status=z['status'],key=False,independent_reencryption=False)
 I=checker();k=z['key'];pt=z['plaintext'];assert I.physical(k,pt)==p['cipher'];I.geom(p)
 assert all(len({sum(pt,[])[q]for q in g})==1 for g in I.groups(p))
 assert all(v<0 or v==pt[b][t]for b,row in enumerate(p['crib'])for t,v in enumerate(row))
 f=p.get('fixed',{})
 if 'D'in f:assert k['D']==f['D']
 if 'read'in f:assert k['read']==f['read']
 for q,c in f.get('D_partial',{}).items():assert k['D'][int(q)]==c
 for a,row in f.get('actions_partial',{}).items():
  actual=list(range(83))
  for x,y in k['swaps'][int(a)]:actual[x]=y;actual[y]=x
  assert actual==row
 if p.get('affine_prior'):
  a=(k['D'][1]-k['D'][0])%83;b=k['D'][0];assert a and all(v==(a*q+b)%83 for q,v in enumerate(k['D']))
 cube=p['cube'];assert k['read'][0]==cube['origin']
 values={'initial'+str(c):k['D'].index(c)for c in range(83)}
 for a,row in enumerate(k['swaps']):
  for pool,pairs in [(1,row[:3]),(2,row[3:])]:
   for j,v in enumerate(sum(sorted([sorted(pair)for pair in pairs]),[])):values[f'e{a}_{pool}_{j}']=v
 assert all(lo<=values[v]<=hi for v,lo,hi in cube['path'])
 exact=pt==answer['source']['pt']
 return dict(status='FAILED_CONTROL'if null else'SOLVED'if exact else'SOLVED_ALTERNATE',key=True,exact_plant_text=exact,independent_reencryption=True,characters=1027,checker='jlp948_independent.load -> arc_tied_935_check.physical',checker_sha256=sha(ROOT/'scripts/arc_tied_935_check.py'))
def collect(base):
 base=Path(base);rows=[];done=sorted((base/'completed').glob('*.json'))
 for f in done:
  r=rd(f);op=ROOT/r['output'];ip=ROOT/r['input'];assert sha(op)==r['output_sha256']and sha(ip)==r['input_sha256'];p=rd(ip);z=rd(op)
  arm=next(a for a in rd(D/'INPUTS.json')['arms']if a['id']==r['arm'])if not r.get('pilot_answer')else dict(answer=r['pilot_answer'],null=r.get('null',False))
  grade=certify(p,z,rd(ROOT/arm['answer']),arm['null']);assert grade==r['grade'];rows.append(dict(id=f.stem,arm=r['arm'],status=grade['status'],sealed=True,seconds=r['seconds']))
 return dict(passed=True,cubes=len(rows),rows=rows,keys=sum(r['status']in ['SOLVED','SOLVED_ALTERNATE','FAILED_CONTROL']for r in rows))
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('base');ap.add_argument('--output');a=ap.parse_args();z=collect(a.base)
 if a.output:Path(a.output).write_text(json.dumps(z,indent=2)+'\n')
 print(json.dumps(z))
