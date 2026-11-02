"""Independent serialized-row and label checker; imports no producer/solver code."""
import os,sys,json,hashlib,math,re,time,collections,datetime
from pathlib import Path
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
sys.dont_write_bytecode=True
import numpy as np
R=Path(__file__).resolve().parent;G=R/'generated';ROOT=R.parents[1]
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:b]) for b in range(9)]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def abc(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '
def numbers(pt,A,table,lex):
 terms=[];oov=0;letters=0;words=0;unknown=0
 for b in pt:
  for t in range(3,len(b)):
   code=b[t-3]*A**3+b[t-2]*A**2+b[t-1]*A+b[t];terms.append(float(table[code]))
  text=''.join(abc(A)[v] for v in b)
  # Locate paired separators, independently of the production split convention.
  spaces=[k for k,c in enumerate(text) if c==' ']
  for left,right in zip(spaces,spaces[1:]):
   token=text[left+1:right]
   if token:
    letters+=len(token);words+=1
    if token not in lex:oov+=len(token);unknown+=1
 assert len(terms)==1000
 return dict(score=math.fsum(terms),oov_chars=oov,closed_chars=letters,closed_tokens=words,oov_tokens=unknown)
def rule(s,f):return s['score']>=f['ngram_floor'] and s['oov_chars']<=f['oov_ceiling']
def topology(pt,p):
 assert list(map(len,pt))==L;flat=sum(pt,[])
 for group in p['groups']:assert len({flat[i] for i in group})==1
 values=[flat[g[0]] for g in p['groups']]
 for i,j in p['neq']:assert values[i]!=values[j]
 for clause in p['clauses']:assert any(values[clause[t]]!=values[clause[t+1]] for t in range(0,48,2))
 for i in range(9):
  for j in range(i+1,9):
   f=24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
   assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
   assert all(pt[i][t:t+24]!=pt[j][t:t+24] for t in range(f+1,min(L[i],L[j])-23))
 for i,j,t in p['sites']:assert pt[i][t]==pt[j][t]
 for x,y in p['edges']:assert flat[x]==flat[y]
def run():
 start=time.monotonic();pins=read(R/'PINS.json');counts=collections.Counter()
 for item in pins['files']:assert sha(ROOT/item['path'])==item['sha256'];counts['unchanged_dependency_pins']+=1
 frozen=read(R/'READABILITY_FREEZE.json');assert sha(R/'READABILITY.md')==frozen['rule_sha256'];assert sha(R/'CALIBRATION.json')==frozen['calibration_sha256']
 for field,name in [('script_sha256','calibrate902.py'),('source_sha256','source902.py'),('common_sha256','common902.py')]:assert sha(R/name)==frozen[field]
 books=read(R/'BOOKS.json');allids=[r['book'] for r in books['rows']];assert len(allids)==len(set(allids))==18
 assert not set(allids)&set(books['excluded_759_source_books'])
 for b in books['rows']:
  assert sha(G/f"pg{b['book']}.txt")==b['raw_sha256'];assert sha(G/f"text{b['book']}.txt")==b['normalized_sha256'];counts['book_pins']+=1
 plans={n:read(G/(n+'.json')) for n in ['REAL27','REAL30','NONE']}
 for name,row in read(R/'PLANS.json').items():assert sha(G/(name+'.json'))==row['sha256']
 models={A:np.load(G/f'lm{A}.npy') for A in [27,30]};lex={A:set(read(G/f'lex{A}.json')) for A in [27,30]}
 for A in [27,30]:
  f=frozen['floors'][str(A)];assert sha(G/f'lm{A}.npy')==f['lm_sha256'];assert sha(G/f'lex{A}.json')==f['lexicon_sha256'];assert float(models[A].max())<=0
  direct=set()
  for bid in books['sets'][str(A)]['T']:direct.update((G/f'text{bid}.txt').read_text().split())
  assert direct==lex[A];counts['lexicons_rebuilt']+=1
 records=[];calrows=[]
 paths=[G/'calibration_packets.jsonl']+[G/f'{name}{A}.jsonl' for A in [27,30] for name in ['heldout','verbatim']]
 for path in paths:
  for line in path.open():
   obj=json.loads(line);r=obj['row'];pt=obj['plaintext'];A=r['A'];assert dig(pt)==r['plaintext_hash'];s=numbers(pt,A,models[A],lex[A])
   assert abs(s['score']-r['score'])<1e-7
   for k in ['oov_chars','closed_chars','closed_tokens','oov_tokens']:assert s[k]==r[k]
   if path.name=='calibration_packets.jsonl':
    topology(pt,plans[f'REAL{A}']);calrows.append(r);counts['C_rows']+=1
   else:
    assert rule(s,frozen['floors'][str(A)])==r['accepted'];records.append(r);counts[r['kind']+'_rows']+=1
    if r['kind']!='VERBATIM':topology(pt,plans[f'REAL{A}'] if r['kind']=='REAL' else plans['NONE'])
   counts['whole_packet_scores']+=1
 # Reconstruct floors from serialized calibration packets, never trust the receipt.
 for A in [27,30]:
  rs=[r for r in calrows if r['A']==A];f=frozen['floors'][str(A)];assert len(rs)==384
  assert min(r['score'] for r in rs)==f['ngram_floor'];assert max(r['oov_chars'] for r in rs)==f['oov_ceiling']
 summary={};passed=[]
 for A in [27,30]:
  d={}
  for kind in ['REAL','NONE','VERBATIM']:
   rs=[r for r in records if r['A']==A and r['kind']==kind];assert len(rs)==512
   d[kind]=dict(n=len(rs),accepted=sum(r['accepted'] for r in rs),rejected=sum(not r['accepted'] for r in rs))
  d['pass']=d['REAL']['rejected']<=5 and d['NONE']['accepted']<=1
  if d['pass']:passed.append(A)
  summary[str(A)]=d
 label='READABILITY_FAILS' if not passed else 'READABILITY_PASSES';h=read(R/'HELDOUT.json')
 assert passed==h['passing_alphabets'] and label==h['label']
 for A,d in summary.items():
  for k in ['REAL','NONE','VERBATIM']:
   for f in ['n','accepted','rejected']:assert d[k][f]==h['per_alphabet'][A][k][f]
 # This stop precedes all search/pilot/gate. No recovered key exists to re-encrypt.
 assert not (R/'GATE.json').exists();assert not read(R/'PILOT.json')['run']
 result=dict(pass_=True,label=label,counts=dict(counts),per_alphabet=summary,passing_alphabets=passed,recovered_keys=0,recovered_key_reencryptions=0,pilot_rows=0,gate_rows=0,scope='Every serialized C/H/NONE/verbatim row, every threshold and source topology; no imported producer, encoder or solver.',seconds=time.monotonic()-start)
 (R/'RECHECK.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
 # Separate verifier work is conservatively charged as numerical worker time.
 p=R/'MACHINE.jsonl';used=sum(json.loads(l)['seconds'] for l in p.read_text().splitlines());assert used+time.monotonic()-start<=3600
 with p.open('a') as f:f.write(json.dumps(dict(stage='independent_checker902',seconds=time.monotonic()-start,total_seconds=used+time.monotonic()-start))+'\n')
if __name__=='__main__':run()
