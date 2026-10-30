import hashlib,json,random
from pathlib import Path
import generator587 as g
R=Path(__file__).parent
D=R/'generated/inputs';D.mkdir(parents=True,exist_ok=True)
reg=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle/results/ciphertext_only_n11_lazy_path_discovery_20261030/REGRESSION.json').read_text())
expected={x['tag']:x['packet_sha256'] for x in reg['tiny_control_hashes']}
rows=[]
for i in range(12):
 tag=463000000+i;p=g.params(6 if i<10 else 7);p['f']=max(p['a'],p['f'])
 p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
 packet,_=g.plant(p,tag);out=dict(tag=tag,params=p,ciphertext=packet['ciphertext'])
 if i in (8,9):
  rand=random.Random(tag)
  for j,row in enumerate(out['ciphertext']):
   new=row[:7]
   for _ in row[7:]:
    x=rand.randrange(p['n']-1);new.append(x+(x>=new[-1]))
   out['ciphertext'][j]=new
 file=D/f'packet{tag}.input.json';file.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 native=D/f'{tag}.native';native.write_text('\n'.join([f"{p['n']} {p['a']} {len(out['ciphertext'])}"]+[' '.join(map(str,[len(row),*row])) for row in out['ciphertext']])+'\n')
 h=hashlib.sha256(file.read_bytes()).hexdigest();rows.append(dict(tag=tag,sha256=h,match=h==expected[tag]))
assert all(x['match'] for x in rows),rows
(R/'INPUTS.json').write_text(json.dumps({'status':'PASS','rows':rows},indent=2,sort_keys=True)+'\n')
print('PASS 12 regenerated input hashes')
