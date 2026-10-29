import json, hashlib, collections as co, math, itertools as it
from pathlib import Path
import step193_census as c
D=Path(__file__).parent; H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/full_partition_information_bound_20261029'); G=D/'generated'
model=json.loads((H/'generated/MODEL.json').read_text()); enc=model['effective_encoders']; pcs=model['plaintext_classes']; joint=co.Counter(); n=0
with (H/'generated/JOINT.jsonl').open() as f, (G/'first.jsonl').open() as g:
 for a,b in it.zip_longest(f,g):
  assert a and b
  i,j,q,v=json.loads(a); E,P,Q,w=json.loads(b)
  assert E==enc[i] and P==pcs[j] and Q==q and v==w, n
  joint[(tuple(tuple(x) for x in E),tuple(P),tuple(Q))]=v; n+=1
assert n==732000
ks=c.keys(5); ep=co.Counter((k[1],k[4],k[5]) for k in ks)
assert [ep[tuple(tuple(x) for x in e)] for e in enc]==model['encoder_multiplicities']
summary=json.loads((H/'SUMMARY.json').read_text()); own=json.loads((D/'FIRST.json').read_text()); assert summary['effective_encoder_multiplicity_histogram']==own['E_mult'] and summary['action_pair_factorized_multiplicity_histogram']==own['F_mult']
for z in 'QMRZ':
 counts=co.Counter(); pcounts=co.Counter()
 for (e,p,q),v in joint.items():
  m=c.mask(q); o={'Q':q,'M':(1,)+m,'R':(1,sum(m)),'Z':()}[z]; counts[o]+=v; pcounts[o,p]+=v
 for cell in summary['observations'][z]['cells']:
  o=tuple(cell['observation']) if isinstance(cell['observation'],list) else cell['observation']
  if z=='Z' and o not in counts: o=()
  assert counts[o]==cell['mass_numerator'],(z,o)
  actual={str(i):pcounts[o,tuple(p)] for i,p in enumerate(pcs) if pcounts[o,tuple(p)]}
  assert actual==cell['plaintext_numerators'],(z,o)
 assert sum(max((v for (o2,p),v in pcounts.items() if o2==o),default=0) for o in counts)==own['obs'][z]['P']['bayes_num']
 hp=sum(-v/1351680*math.log2(v/counts[o]) for (o,p),v in pcounts.items()); assert abs(hp-own['obs'][z]['P']['conditional'])<1e-10
# Independent physical deck replay, without using path().
w=json.loads((H/'WITNESSES.json').read_text()); members=w['full_collision']['members']+w['full_improvement']['representatives']; outputs=[]
for m in members:
 s=tuple(m['S']); r=tuple(m['readers']); ts=list(map(tuple,m['transpositions'])); u=[tuple(s[t[i]] for i in range(5)) for t in ts]; src=m['plaintext']; d0=m['D0']
 assert len({c.follow(s,i) for i in range(5)})==5 and len(set(r))==2 and sorted(d0)==list(range(5))
 assert all(sum(t[i]!=i for i in range(5))==2 and tuple(t[t[i]] for i in range(5))==tuple(range(5)) for t in ts)
 assert all(u[a][b]!=r[a] for a in range(2) for b in r) and [list(x) for x in u]==m['actions']
 assert src[0]==src[4] and src[1]!=src[5] and set(src)<=set((0,1))
 out=[]
 for body in (src[:4],src[4:]):
  deck=d0[:]
  for a in body:
   out.append(deck[r[a]]); deck=[deck[u[a][i]] for i in range(5)]
 assert out==m['ciphertext'] and list(c.canon(out))==list(c.canon(m['site_path'])); outputs.append(out)
assert outputs[0]==outputs[1] and outputs[2]!=outputs[3] and c.mask(outputs[2])==c.mask(outputs[3])
nu=json.loads((H/'NONUNIFORM_LEGAL.json').read_text()); nc=[]
for key in nu['keys']:
 s,r,t0,t1=map(tuple,key); us=[tuple(s[t[i]] for i in range(4)) for t in (t0,t1)]; assert len({c.follow(s,i) for i in range(4)})==4 and all(sum(t[i]!=i for i in range(4))==2 for t in (t0,t1)) and len(set(r))==2 and all(us[a][b]!=r[a] for a in range(2) for b in r)
 out=[]
 for body in (nu['source'][:4],nu['source'][4:]):
  deck=list(range(4))
  for a in body: out.append(deck[r[a]]); deck=[deck[us[a][i]] for i in range(4)]
 nc.append(out)
assert nc==nu['ciphertexts'] and nc[0]!=nc[1] and c.canon(nc[0])==c.canon(nc[1])
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
freeze=json.loads((H/'FREEZE.json').read_text()); pins={x['path']:sha(H/x['path'])==x['sha256'] and (H/x['path']).stat().st_size==x['bytes'] for x in freeze['files']}
manifest=json.loads((H/'GENERATED_MANIFEST.json').read_text()); pins.update({x['path']:sha(H/x['path'])==x['sha256'] and (H/x['path']).stat().st_size==x['bytes'] for x in manifest['files']}); assert all(pins.values())
assert sha(G/'first.jsonl')==sha(G/'second.jsonl')
files=[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(G.glob('*')) if p.is_file()]
(D/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_bytes':sum(x['bytes'] for x in files)},indent=2)+'\n')
(D/'COMPARISON.json').write_text(json.dumps({'historical_full_joint_cells_equal':n,'historical_E_prior_entries_equal':len(enc),'historical_QMRZ_plaintext_posteriors':'all equal','bayes_direct_maximum':'pass','entropy_identity_tolerance':1e-10,'physical_witnesses_pass':len(members),'nonuniform_legal':'pass','pins':pins,'own_tables_byte_identical':True,'producer_code_consulted':False},indent=2)+'\n')
