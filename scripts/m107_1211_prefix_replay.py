"""Independent physical replay of all full and partial returned puzzle keys."""
from m107_1211_common import *

def physical(c,w):
 k=w['key'];sigma=w['sigma'];tau=w['tau'];assert sorted(sigma)==list(range(83));assert tau==c['tau_fixed'];out=[]
 for field,menu in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:assert k[field]in c[menu]
 assert len(k['offsets'])==9 and all(o in opts for o,opts in zip(k['offsets'],c['body_offsets']))
 for b,row in enumerate(w['plaintext']):
  state=c['initial'];rr=[]
  for t,a in enumerate(row):
   if t in c['resets']or(c['copy_start_reset']and t==ALIGN[b]):state=c['reset'][state]
   off=0 if t==0 else c['steps'][tau[c['context'][state]]];coord=t if t<49 else c['warp_table'][t-ALIGN[b]-c['warp_min']]+k['offsets'][b];h=(coord+off)%k['period']+k['period']*k['rank'];site=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83;zz=(site+7*h+5)%83;target=(zz.bit_count()%(1+h%6),zz);g=0
   for y in range(83):
    yy=(y+7*h+5)%83;g+=((yy.bit_count()%(1+h%6),yy)<target)
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    g=(pow((g+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[g]);state=c['trans_early'if t<24 else'trans_late'][state][a]
  out.append(rr)
 return out

def main():
 rows=[];literal=[]
 for p in sorted(R.glob('SEAL_*.json')):
  seal=read(p)
  if not seal.get('output'):continue
  assert pin(ROOT/seal['output']['path'])==seal['output'];o=read(ROOT/seal['output']['path']);spec=read(ROOT/seal['input']['path'])
  for kind,w in [('full',o if o.get('status')=='SAT'else None),('certified_prefix',o.get('certified_prefix')),('prefix_witness',o.get('prefix_witness'))]:
   if not w:continue
   ct=physical(spec['config'],w);want=[r[:len(v)]for r,v in zip(spec['ct'],w['plaintext'])];assert ct==want,(p.name,kind);row=dict(tag=p.stem[5:],kind=kind,cells=sum(map(len,ct)),physical_reencryption=True);rows.append(row)
   if row['tag'].startswith('Eye_')and'_parent'not in row['tag']and'_contrast'not in row['tag']:
    text=[''.join(ABC[a]for a in r)for r in w['plaintext']];literal.append(row|dict(plaintext=text));print(json.dumps(dict(RETURNED_EYE_TEXT=row,plaintext=text),ensure_ascii=False),flush=True)
 dump('PREFIX_REPLAY1211',dict(utc=utc(),status='PASS',returned_keys=len(rows),rows=rows,Eye_literal_outputs=literal,method='Literal scalar rank counting; direct declared DFA state transitions and public coordinate table; independent of solver, matching, rank LUT, encoder and analytic-count verifier. Mutant controls replay their deliberately mutated serialized model, never count as legal original-model recovery.'))
if __name__=='__main__':main()
