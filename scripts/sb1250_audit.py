"""Input-only reproduction, frozen-byte checks and compact ignored-bulk manifest."""
from sb1250_model import *
import sb1250_model as model
def manifest():
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and'/cache/'not in str(p)]
 dump('BULK_MANIFEST1250',dict(utc=utc(),files=files,total_bytes=sum(x['bytes']for x in files),excluded='Task-local cache contents only; retained native consensus input files in tmp are included.',regeneration='Restore the pinned public source bodies/raw hashes. Named venv Python -B scripts/sb1250_audit.py reproduces all208 synthetic input/control hashes without puzzle solver calls. Current packets use the exact-support generator; legacy packets use the AST keygen atda07c3ae4. Full numerical regeneration additionally uses the frozen consensus.cpp binary and the recorded campaign/child budgets, preserving existing seals and using only fresh authorized seeds for new research.',dependencies='Python3.12,ortools,clang++; no package installed in this task.'))
def main():
 clock('final_input_audit');assert(R/'EXACT_LADDER1250.json').exists();current=model.keygen
 b=subprocess.check_output(['git','show','da07c3ae4:scripts/sb1250_model.py'],text=True);nodes=[x for x in ast.parse(b).body if isinstance(x,ast.FunctionDef)and x.name=='keygen'];ns=dict(random=random);exec(compile(ast.Module(body=nodes,type_ignores=[]),'preserved_permissive_keygen','exec'),ns);legacy=ns['keygen'];checks=[]
 for name,kind in [('ENCODER_PERMISSIVE1250','old_controls'),('ENCODER1250','controls')]:
  d=read(R/(name+'.json'));model.keygen=legacy if kind.startswith('old')else current;base=1250000100000 if kind.startswith('old')else 1250001000000
  for r in d['roundtrips']:
   i=r['seed']-base;p,a=plant('EN'if i%2==0 else'FI',r['seed'],r['s']);assert sha(json.dumps(p,sort_keys=True).encode())==r['input_sha256'];checks.append(dict(kind=kind,seed=r['seed'],pass_hash=True))
 for name,kind in [('PROBES_PERMISSIVE1250','old_probes'),('PROBES1250','probes')]:
  model.keygen=legacy if kind.startswith('old')else current
  for row in read(R/(name+'.json'))['rows']:
   for r in row['cases']:
    p,a=plant(r['language'],r['seed'],row['s']);assert sha(json.dumps(p,sort_keys=True).encode())==r['input_sha256'];hit,_=probes(a['plaintext'],a['key']);assert[len(h)for h in hit]==r['probed_per_letter']
    if r['alternative']:
     z=r['alternative']['letter'];x,y=r['alternative']['rows'];k=a['key'];kk=dict(k,T=[v[:]for v in k['T']]);kk['T'][z][x],kk['T'][z][y]=kk['T'][z][y],kk['T'][z][x];assert x not in hit[z]and y not in hit[z];assert sum(j!=v for j,v in enumerate(kk['T'][z]))<=row['s'];assert encode(a['plaintext'],kk)==p['ciphertext']
    checks.append(dict(kind=kind,seed=r['seed'],pass_hash=True,probes_replayed=True))
 for ap in sorted((G/'answers').glob('*pilot_s*.json')):
  tag=ap.stem;a=read(ap);s=int(re.search(r'_s(\d+)_',tag)[1]);model.keygen=current if tag.startswith('exact_')else legacy;p,_=plant(a['language'],a['seed'],s);actual=read(G/'inputs'/(tag+'.json'));assert actual==p;assert verify(p,a['key']);checks.append(dict(kind='pilot_input',tag=tag,seed=a['seed'],pass_hash=True))
 model.keygen=current;pins=[]
 for r in read(R/'PINS1250.json')['pins']:
  p=ROOT/r['original'];same=sha(p.read_bytes())==r['local']['sha256'];assert same;assert pin(ROOT/r['local']['path'])==r['local'];pins.append(dict(path=r['original'],unchanged=True))
 for r in read(R/'PINS1250.json')['A27']:assert pin(ROOT/r['path'])==r
 f=read(R/'EXACT_FREEZE1250.json');frozen=[]
 for r in f['implementation']:
  if Path(r['path']).name in('sb1250_common.py','sb1250_campaign.py','sb1250_exactcampaign.py','sb1250_solver.py','sb1250_model.py','sb1250_consensus.cpp','consensus'):
   assert pin(ROOT/r['path'])==r;frozen.append(r['path'])
 dump('INPUT_REPRODUCTION1250',dict(utc=utc(),checks=checks,total=len(checks),historical_pins=pins,frozen_numerical_files=frozen,A27_unchanged=True,no_solver_calls=True,scope='Task-owned synthetic input and engineering control hashes only; legacy generator is extracted by AST from its preserved commit. No Eye/private/concurrent scientific input read.'))
 manifest()
 clock('final_input_audit_complete')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='manifest':manifest()
 else:main()
