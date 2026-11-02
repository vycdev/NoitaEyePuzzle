"""Independent receipt recount; no production encoder, native search, or feature import."""
import os,sys,json,hashlib,math,collections,types,time,datetime
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[1];G=R/'generated';O=ROOT/'results/small_key_gate_20261102/generated'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
sys.dont_write_bytecode=True
import numpy as np
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:b]) for b in range(9)]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def load(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(Path(path).read_bytes(),str(path),'exec'),m.__dict__);return m
PHYS=load('independent_physical_checker904',R/'checker898_reused904.py')
MODELS={};BOOKS={};COUNTS=collections.Counter()
def metric(pt,A):
 if A not in MODELS:
  ids=read(ROOT/'results/small_key_gate_20261102/BOOKS.json')['sets'][str(A)]['T'];freq=collections.Counter()
  for bid in ids:freq.update((O/f'text{bid}.txt').read_text().split())
  MODELS[A]=(freq,np.load(O/f'lm{A}.npy'),sum(freq.values())+.1*(len(freq)+1))
 freq,lp,total=MODELS[A];abc='abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' ';costs=[];terms=[];oov=0;closed=0
 for body in pt:
  for t in range(3,len(body)):
   a,b,c,d=body[t-3:t+1];terms.append(float(lp[((a*A+b)*A+c)*A+d]))
  token=[];started=False
  for a in body:
   if a==A-1:
    if started and token:
     w=''.join(token);costs.append(math.log(total)-math.log(freq.get(w,0)+.1)+(0 if w in freq else 2*len(w)));oov+=0 if w in freq else len(w);closed+=len(w)
    token=[];started=True
   elif started:token.append(abc[a])
 return dict(score=math.fsum(terms),word=math.fsum(costs),oov=oov,closed=closed)
def accept(m,r):
 # Independent fsum vs production body-wise sums differs at calibration
 # envelope endpoints by sub-picounit roundoff. Verification tolerance only;
 # no production threshold or heldout classification changes.
 return m['score']>=r['ngram_floor']-1e-7 and m['word']<=r['word_ceiling']+1e-7
def framing(pt):
 assert [len(x) for x in pt]==L
 for i,j,f in TREE:assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
 COUNTS['opening_packets']+=1
def provenance(pt,A,wins):
 abc='abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' ';covered=set();assert len({w['book'] for w in wins})==1
 for w in wins:
  bid=w['book']
  if bid not in BOOKS:BOOKS[bid]=(O/f'text{bid}.txt').read_text()
  text=BOOKS[bid];s=w['offset'];n=w['length'];b=w['body'];t=w['target_start'];actual=''.join(abc[a] for a in pt[b][t:t+n])
  assert actual==text[s:s+n] and (s==0 or text[s-1]==' ') and actual[0]!=' '
  assert actual[-1]==' ' if w['trailing_space'] else actual[-1]!=' ' and text[s+n]==' '
  assert not t or pt[b][t-1]==A-1
  covered.update(OFF[b]+t+j for j in range(n))
 assert len(covered)==1027;COUNTS['provenance_characters']+=len(covered)
def physical(q,k,pt):
 assert PHYS.physical(pt,k)==q['ciphertext'] and PHYS.physical(q['ciphertext'],k,True)==pt
 COUNTS['independent_reencryptions']+=1

def run():
 t=time.monotonic();rules=read(R/'CALIBRATION.json')['rules'];freeze=read(R/'READABILITY_FREEZE.json');assert sha(R/'READABILITY.md')==freeze['rule_sha256']
 for name,h in freeze['pins'].items():assert sha(R/name)==h,('READABILITY_PIN',name)
 for f in read(R/'PINS.json')['files']:assert sha(ROOT/f['path'])==f['sha256'],('DEPENDENCY_PIN',f['path'])
 for old,new in [('independent898.py','encoder898_reused904.py'),('checker898.py','checker898_reused904.py'),('search898.cpp','search898_reused904.cpp'),('source759_898.cpp','source759_904.cpp'),('detect759_898.cpp','detect759_904.cpp')]:assert sha(ROOT/'results/small_key_solver_20261102'/old)==sha(R/new)
 for line in (G/'filler_validation.jsonl').read_text().splitlines():
  q=json.loads(line);framing(q['plaintext']);provenance(q['plaintext'],q['A'],q['windows']);COUNTS['filler_validation_rows']+=1
 cal=collections.defaultdict(list);held=collections.defaultdict(list)
 for stage,coll in [('calibration',cal),('heldout',held)]:
  for line in (G/f'{stage}_packets.jsonl').read_text().splitlines():
   q=json.loads(line);row=q['row'];packet=q['packet'];pt=packet['plaintext'];A=row['A'];framing(pt);m=metric(pt,A)
   assert digest(pt)==row['plaintext_hash'] and abs(m['score']-row['score'])<1e-7 and m['oov']==row['oov_chars'] and m['closed']==row['closed_chars']
   assert abs(m['word']-(row['unigram_cost']+2*row['oov_chars']))<1e-7
   if row['kind']=='NATURAL':provenance(pt,A,packet['windows'])
   if stage=='heldout':assert accept(m,rules[str(A)])==row['accepted']
   coll[(A,row['kind'])].append(m);COUNTS[stage+'_rows']+=1
 for A in [27,30]:
  r=rules[str(A)];tr=cal[(A,'NATURAL')];nu=cal[(A,'NONE')];assert len(tr)==len(nu)==384
  assert abs(min(m['score'] for m in tr)-r['ngram_floor'])<1e-7 and abs(max(m['word'] for m in tr)-r['word_ceiling'])<1e-7
  assert sum(not accept(m,r) for m in tr)==r['natural_rejections']==0 and sum(accept(m,r) for m in nu)==r['NONE_accepted']==0
 heldsum={}
 for A in [27,30]:
  r=rules[str(A)];ss=dict(n=512,natural_rejected=sum(not accept(m,r) for m in held[(A,'NATURAL')]),NONE_accepted=sum(accept(m,r) for m in held[(A,'NONE')]),word_salad_accepted=sum(accept(m,r) for m in held[(A,'WORD_SALAD')]))
  for k,v in ss.items():assert read(R/'HELDOUT.json')['summaries'][str(A)][k]==v
  heldsum[str(A)]=ss
 seal=read(R/'PILOT_SEAL.json');manifest=read(G/'pilot_INPUTS.json');pilot=read(R/'PILOT.json');rankrows=read(R/'PILOT_RANKS.json')['rows'];assert len(seal['outputs'])==len(manifest)==len(pilot['rows'])==24
 assert seal['manifest_sha256']==sha(G/'pilot_INPUTS.json') and seal['all_outputs_sealed_before_answers'];ps=0;positives=0;caps=0;null_ok=True
 for inp,sm,r in zip(manifest,seal['outputs'],pilot['rows']):
  case=inp['case'];ip=R/inp['path'];ap=G/f'pilot_sealed_answers/{case}.json';op=G/f'pilot_outputs/{case}.json';assert sha(ip)==inp['sha256'] and sha(ap)==inp['answer_sha256'] and sha(op)==sm['sha256']==r['output_sha256'];q=read(ap);s=read(op);A=q['A'];k=s['best_key']
  assert s['input_sha256']==sha(ip) and r['found']==s['found'] and r['capped']==s['capped'] and r['tested_words']==s['tested_words'];caps+=s['capped']
  if q['kind'] in ['PLANT','NONE']:physical(q,q['key'],q['plaintext']);framing(q['plaintext'])
  if k:physical(q,k,s['plaintext']);assert accept(metric(s['plaintext'],A),rules[str(A)])
  if q['kind']=='PLANT':
   correct=0 if not k else sum(a==b for x,y in zip(q['plaintext'],s['plaintext']) for a,b in zip(x,y));assert correct==r['correct'];ok=not s['capped'] and correct==1027 and k is not None;ps+=ok;assert r['pass_record']==ok;provenance(q['plaintext'],A,q['windows'])
  else:
   positives+=k is not None;ok=not s['capped'] and k is None;null_ok &=ok;assert r['pass_record']==ok
   if q['kind']=='759':
    flat=sum(q['parent'],[]);new=sum(q['ciphertext'],[])
    for b in range(9):assert collections.Counter(q['parent'][b])==collections.Counter(q['ciphertext'][b]) and all(a!=c for a,c in zip(q['ciphertext'][b],q['ciphertext'][b][1:]))
    for pos in range(1027):
     if q['fixed'][pos]:assert new[pos]==flat[pos]
     elif q['mask'][pos]:assert new[pos]==q['receipt']['permutation'][flat[pos]]
    COUNTS['759_preservation_records']+=1
  COUNTS['pilot_rows']+=1
 assert ps==pilot['plant_successes'] and positives==pilot['null_accepted'] and caps==pilot['null_capped'] and pilot['pass_pilot']==(ps>=7 and null_ok)
 for rr in rankrows:assert not rr['capped'] and rr['found']==1 and rr['best_is_truth'] and rr['true_key_rank']==1
 # Independently check every selected cost-probe key too.
 for q,r in zip(read(G/'cost_packets.json'),read(R/'COST.json')['rows']):
  if r['probe']['best_key']:physical(q,r['probe']['best_key'],r['probe']['plaintext'])
 # Replay the64 pre-pilot truth-retention controls with the independent
 # physical cipher. Filler replay supplies only public-book source text.
 filler=load('filler_replay904',R/'filler904.py');retained=0
 for r in read(R/'PRUNE_CONTROLS.json')['rows']:
  p=filler.natural(r['A'],r['book'],r['seed']);pt=p['plaintext'];cipher=PHYS.physical(pt,r['true_key']);assert digest(cipher)==r['ciphertext_hash']
  assert PHYS.physical(cipher,r['true_key'],True)==pt
  a=accept(metric(pt,r['A']),rules[str(r['A'])]);assert a==r['retained']==r['truth_passes_frozen_rule'];retained+=a;COUNTS['prune_control_rows']+=1
 assert retained==read(R/'PRUNE_CONTROLS.json')['retained']==63
 if '--partial' in sys.argv:
  out=dict(passed=True,partial=True,counts=dict(COUNTS),heldout=heldsum,pilot_plant_successes=ps,pilot_null_positive=positives,pilot_null_capped=caps,seconds=time.monotonic()-t)
  (R/'PARTIAL_RECHECK.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out),flush=True);return
 full=read(R/'FULL_NULL.json');fs=read(G/'full_null_output.json');inp=read(G/'full_null_input.json');commit=read(R/'FULL_NULL_COMMITMENT.json');fseal=read(R/'FULL_NULL_SEAL.json');assert sha(G/'full_null_input.json')==commit['input_sha256'] and sha(G/'full_null_output.json')==fseal['output_sha256'] and sha(G/'full_null_sealed_answer.json')==commit['answer_sha256'];answer=read(G/'full_null_sealed_answer.json');physical(answer,answer['key'],answer['plaintext'])
 assert full['tested_words']==fs['tested_words'] and full['capped']==fs['capped'] and full['found']==fs['found'];assert full['full_word_checks']>fs['tested_words'] if fs['capped'] else full['full_word_checks']==fs['tested_words']
 if fs['best_key']:physical(inp,fs['best_key'],fs['plaintext'])
 label='NULL_UNRESOLVED' if fs['capped'] else 'GATE_FAILED' if fs['best_key'] or not pilot['pass_pilot'] else 'GATE_READY'
 assert full['label']==label
 assert not (R/'GATE.json').exists() and not any(G.glob('gate_inputs*'))
 out=dict(passed=True,label=label,counts=dict(COUNTS),heldout=heldsum,pilot_plant_successes=ps,pilot_null_positive=positives,pilot_null_capped=caps,pilot_truth_ranks=[r['true_key_rank'] for r in rankrows],full_null_capped=fs['capped'],full_null_found=fs['found'],full_null_checks=fs['tested_words'],full_null_total_checks=full['full_word_checks'],gate_generated=False,gate_run=False,Eye_read_or_trial=False,seconds=time.monotonic()-t,independence='Separate physical card-position checker reused unchanged898; independently reconstructed T word score, full4gram sums, provenance, all serialized C/H/pilot rows, null preservation, seal/pin hashes and final label.')
 (R/'RECHECK.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':run()
