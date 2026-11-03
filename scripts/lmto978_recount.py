"""Independent position-forward witness replay and sealed receipt recount."""
from lmto978_common import *
import copy
import math

def verify(p,x,txt=None):
 k=x['key'];r=k['read'];deck=k['D'];sw=k['swaps'];n=83;a=27
 assert sorted(deck)==list(range(n)) and len(set(r))==a
 assert sum((r[(j+1)%a]-r[j])%n for j in range(a))==n
 assert all((q+1)%n not in r for q in r)
 X=sorted(r)[:14];Y=[q for q in range(n) if q not in r][:13]
 def family(row,letter):
  assert len(row)==6 and len(set(sum(row,[])))==12
  fam=p.get('family',0)
  if p.get('unstructured_kernel'):
   assert all(x in X and y in X for x,y in row[:3]) and all(x in Y and y in Y for x,y in row[3:]);return
  for side,part in [(X,row[:3]),(Y,row[3:])]:
   actual={frozenset(z) for z in part};found=False
   for u in range(len(side)):
    for v in range(4 if fam>=3 else 1):
     start=u+letter if fam==2 else u;order=list(range(6))
     if fam==3 and (letter&v).bit_count()%2:order=[0,2,1,4,3,5]
     if fam==4:
      turn=(letter+v*(letter//3))%5;roster=[0]+[1+(j+turn)%5 for j in range(5)];order=[roster[j] for pair in [(0,5),(1,4),(2,3)] for j in pair]
     want={frozenset((side[(start+order[2*j])%len(side)],side[(start+order[2*j+1])%len(side)])) for j in range(3)}
     if actual==want:found=True
   assert found
 for letter,row in enumerate(sw):family(row,letter)
 if p.get('family',0)==0 and not p.get('unstructured_kernel'):assert all({frozenset(q) for q in row}=={frozenset(q) for q in sw[0]} for row in sw)
 maps=[]
 for row in sw:
  m=list(range(n))
  for q,z in row:m[q],m[z]=m[z],m[q]
  maps.append(m)
 if txt:
  lines=Path(txt).read_text().splitlines();ii=list(map(int,lines[1].split()));rr=list(map(int,lines[2].split()));mm=list(map(int,lines[3].split()))
  assert all(q<0 or deck[q]==c for c,q in enumerate(ii));assert all(v<0 or r[j]==v for j,v in enumerate(rr));assert all(v<0 or maps[j//83][j%83]==v for j,v in enumerate(mm))
 plaintext=[];positions0=[deck.index(c) for c in range(n)]
 for tape in p['cipher']:
  positions=positions0[:];text=[];replayed=[]
  for t,glyph in enumerate(tape):
   choices=[j for j,q in enumerate(r) if q==positions[glyph]];assert len(choices)==1
   letter=(choices[0]-sum(q+1 for q in text[-3:]))%a;text.append(letter)
   # Independent push-position replay: rotate each named card then apply swap.
   for c in range(n):positions[c]=(positions[c]-1)%n
   if t>=3:positions=[maps[text[t-3]][q] for q in positions]
  assert text==x['plaintext'][len(plaintext)];plaintext.append(text)
 # Re-emit with an independently reconstructed inverse-position deck.
 for text,tape in zip(plaintext,p['cipher']):
  positions=positions0[:]
  for t,v in enumerate(text):
   s=(sum(text[max(0,t-3):t+1])+min(3,t))%a
   assert positions[tape[t]]==r[s]
   positions=[(q-1)%n for q in positions]
   if t>=3:positions=[maps[text[t-3]][q] for q in positions]
 assert all(v<0 or plaintext[b][t]==v for b,row in enumerate(p['crib']) for t,v in enumerate(row))
 for i,j,f in p.get('tree',[]):assert plaintext[i][:f]==plaintext[j][:f] and plaintext[i][f]!=plaintext[j][f]
 for h in p.get('passages',[]):assert plaintext[h['i']][h['start']:h['end']]==plaintext[h['j']][h['other_start']:h['other_end']]
 return sum(map(len,plaintext))


def main():
 boundary('stage6_recount_start');tic=time.monotonic();rows=[];chars=0;diagnostic_chars=0
 subprocess.run([sys.executable,'-B',str(ROOT/'scripts/lmto978_engineering_v1_build.py')],check=True)
 assert pin(G/'engineering_v1/rebuilt.cpp')['sha256']==read(D/'ENGINEERING_V1.json')['source']['sha256']
 binaries={pin(ROOT/'results/tied_one_975_20261103/generated/solver')['sha256']}
 for name in ['solver','truth_trace']:
  if (G/name).exists():binaries.add(pin(G/name)['sha256'])
 if (G/'engineering_v1/solver').exists():binaries.add(pin(G/'engineering_v1/solver')['sha256'])
 for sp in sorted((G/'outputs').glob('*.SEAL.json')):
  seal=read(sp);op=ROOT/seal['output']['path'];ip=ROOT/seal['input']['path']
  assert pin(op)==seal['output'] and pin(ip)==seal['input']
  assert seal['binary']['sha256'] in binaries
  if seal.get('model'):assert pin(ROOT/seal['model']['path'])==seal['model']
  if seal.get('diagnostic_truth'):assert pin(ROOT/seal['diagnostic_truth']['path'])==seal['diagnostic_truth']
  x=read(op);valid=False;counted=0
  if x.get('key'):
   pp=seal.get('packet') or read(op.with_suffix('.INPUT.json'))['packet']
   assert pin(ROOT/pp['path'])==pp;p=read(ROOT/pp['path'])
   counted=verify(p,x,ip);valid=True
   if seal.get('no_recovery_credit'):diagnostic_chars+=counted
   else:chars+=counted
  else:assert not x.get('plaintext')
  rows.append(dict(tag=op.stem,status=x['status'],key=valid,characters=counted,diagnostic=seal.get('no_recovery_credit',False),seal=pin(sp),output=pin(op)))
 # Recount every published recovery and control key directly from sealed outputs.
 for name in ['BASELINE_RESULTS.json','PILOT_RESULTS.json','GATE_RESULTS.json']:
  if not (D/name).exists():continue
  for row in read(D/name)['rows']:
   p=read(ROOT/row['input']['path']);x=read(ROOT/row['output']['path']);g=row['grade']
   assert g['valid']==bool(x.get('key')) and g['total']==sum(map(len,p['cipher']))
   if row['kind']=='wrong' and row['rung']>0:
    ap=Path(row['answer_path']) if 'answer_path' in row else G/'answers'/f"{row['answer_id']}.json"
    planted=read(ap)['source']['pt']
    assert any(v>=0 and v!=planted[b][t] for b,rr in enumerate(p['crib']) for t,v in enumerate(rr))
   if x.get('key'):
    verify(p,x)
    ap=Path(row['answer_path']) if 'answer_path' in row else G/'answers'/f"{row['answer_id']}.json"
    ans=read(ap)['source']['pt'];n=sum(a==b for r,s in zip(ans,x['plaintext']) for a,b in zip(r,s))
    assert n==g['correct'] and g['recovered']==(n/g['total']>=.98)
   else:assert not g['recovered'] and g['correct']==0
 control=read(D/'CONTROLS.json')
 for r in control['historical']:
  x=read(G/'outputs'/f"{r['tag']}.json");a=read(r['answer'])['source']['pt']
  n=sum(v==w for aa,bb in zip(a,x['plaintext']) for v,w in zip(aa,bb))
  assert n==r['grade']['correct']==1027 and r['grade']['recovered']
 for j in range(4):
  v=read(G/'outputs'/f'F2_C_V3_{j}.json');l=read(G/'outputs'/f'F2_C_LM_{j}.json')
  assert v['plaintext']==l['plaintext']
  assert read(G/'outputs'/f'F2_X_LM_V3_{j}.json')['key']==v['key']
  assert read(G/'outputs'/f'F2_X_V3_LM_{j}.json')['key']==l['key']
 if (D/'TRUTH_ORDERING.json').exists():
  records={r['name']:r for r in read(G/'pilot_records.json')}
  for r in read(D/'TRUTH_ORDERING.json')['rows']:
   x=read(ROOT/r['output']['path']);tr=x['oracle_trace'];pt=read(records[r['name']]['answer_path'])['source']['pt']
   assert r['first_unknown']==x['first_unknown_ranks']
   assert all(v==pt[b][t] and 1<=rank<=size for b,t,v,rank,size in r['first_unknown'])
   assert all(1<=z[3]<=z[4] for z in tr)
   assert sum(z[3]-1 for z in tr if z[0])==r['truth_discrepancy_cost']==x['truth_discrepancy_cost']
   if r['complete']:assert x['plaintext']==pt
 frames=[]
 from lmto978_source import prose,make_key
 for ap in sorted((G/'answers').glob('*.json')):
  a=read(ap)
  if 'key' not in a or not (G/'inputs'/ap.name).exists():continue
  src=a['source'];pt=src['pt'];p=read(G/'inputs'/ap.name);p['crib']=pt;p['unstructured_kernel']=a['kernel']
  if a['kernel']:assert len({canon(sorted(sorted(pair) for pair in row)) for row in a['key']['swaps']})>1
  assert make_key(0,src['seed']+10000,a['kernel'])[0]==a['key']
  assert prose(src['book'],src['seed'])==src
  # Reconstruct copied fields independently of the source generator.
  base=src['base'];text=(G/'books'/f"text{src['book']}.txt").read_text();assembled=[[-1]*len(r) for r in base]
  for w in src['windows']:
   b=w['body'];start=w['target_start'];values=[ABC.index(c) for c in text[w['offset']:w['offset']+w['length']]]
   assert all(v<0 for v in assembled[b][start:start+len(values)]);assembled[b][start:start+len(values)]=values
  assert assembled==base
  lens=list(map(len,base));off=[sum(lens[:i]) for i in range(len(lens))];parent=list(range(sum(lens)))
  def root(q):
   while parent[q]!=q:parent[q]=parent[parent[q]];q=parent[q]
   return q
  def join(x,y):
   x,y=root(x),root(y);parent[max(x,y)]=min(x,y)
  for i,j,f in p['tree']:
   for t in range(f):join(off[i]+t,off[j]+t)
  for h in p['passages']:
   for t in range(-3,h['length']):join(off[h['i']]+h['start']+t,off[h['j']]+h['other_start']+t)
  fb=sum(base,[]);fp=sum(pt,[]);assert all(v==fb[root(q)] for q,v in enumerate(fp))
  verify(p,dict(key=a['key'],plaintext=pt));good=0
  for h in p['passages']:
   u=p['cipher'][h['i']][h['start']:h['end']];v=p['cipher'][h['j']][h['other_start']:h['other_end']]
   assert all((u[x]==u[y])==(v[x]==v[y]) for x in range(len(u)) for y in range(x));good+=1
  assert good==18 and len(p['tree'])==36
  frames.append(dict(packet=p['id'],passages=good,forks=36))
 for p in read(D/'PINS.json')['pins']:assert pin(ROOT/p['path'])==p
 for p in read(D/'HISTORICAL_PIN_SUPPLEMENT.json')['pins']:assert pin(ROOT/p['path'])==p
 for p in read(D/'PIPELINE_FREEZE.json')['sources']:assert pin(ROOT/p['path'])==p
 metadata=read(ROOT/'results/struct_actions_970_20261103/BOOKS.json')['rows']+read(D/'BASELINE_BOOKS.json')['rows']
 for r in metadata:
  path=G/'books'/f"text{r['book']}.txt"
  if path.exists():assert pin(path)['sha256']==r['normalized']['sha256']
 for freeze in ['MODEL_FREEZE.json','SOLVER_FREEZE.json']:
  f=read(D/freeze)
  for item in [f.get('binary'),f.get('model')]+f.get('sources',[]):
   if item:assert pin(ROOT/item['path'])==item
 tiny=read(D/'TINY.json');assert len(tiny['cases'])==20
 assert sum(r['all_key_text_tuples'] for r in tiny['cases'])==8678400
 assert all(r['brute']==r['clock_dfs'] and r['brute_set_hash']==r['dfs_set_hash'] for r in tiny['cases'])
 for r in tiny['cases']:
  assert r['all_key_text_tuples']==r['N']*math.comb(r['N']-r['A']-1,r['A']-1)*math.factorial(r['N'])*r['A']**r['length']
 result=dict(status='RECOUNT_PASS',sealed_outputs=len(rows),witnesses=sum(r['key'] and not r['diagnostic'] for r in rows),diagnostic_witnesses=sum(r['key'] and r['diagnostic'] for r in rows),independent_replayed_characters=chars,diagnostic_characters=diagnostic_chars,rows=rows,all_pins_preserved=True,source_packets=len(frames),source_passage_checks=sum(r['passages'] for r in frames),source_fork_checks=sum(r['forks'] for r in frames),source_frames=frames,tiny_cases=20,tiny_exhaustive_tuples=8678400,method='Separate card-position push replay, independent legal rank-stencil enumeration, full crib/passage/fork checks, source-window reconstruction and independent grade arithmetic. Diagnostic witnesses are explicitly excluded from recoveries.')
 write(D/'RECOUNT.json',result);charge('independent_recount',time.monotonic()-tic)
 write(D/'SHA_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],sources=[pin(p) for p in sorted((ROOT/'scripts').glob('lmto978_*')) if p.is_file()]))
 write(D/'STAGE6.json',boundary('stage6_recount_complete'));print({k:result[k] for k in ['status','sealed_outputs','witnesses','diagnostic_witnesses','independent_replayed_characters']},flush=True)
if __name__=='__main__':main()
