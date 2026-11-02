"""Separate checker: physical898 replay, warmup completeness, counts and labels.
No production encoder, search wrapper, generator or evaluator imports.
"""
import os,sys,json,hashlib,time,math,types,ctypes as C,itertools,collections,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/b2_crib_rung_20261102';G=R/'generated'
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[n]='1'
sys.dont_write_bytecode=True
import numpy as np
LENS=[98,102,117,101,136,123,118,119,113];OFF=[sum(LENS[:b]) for b in range(9)];LS=[6,8,12,16,24,32,48]
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def load(name,p):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(Path(p).read_bytes(),str(p),'exec'),m.__dict__);return m
PH=load('independent_checker898_for919',ROOT/'results/small_key_solver_20261102/checker898.py')

def run():
 t=time.monotonic();now=datetime.datetime.now(datetime.timezone.utc);assert (now-datetime.datetime.fromisoformat('2026-11-02T16:12:23+00:00')).total_seconds()<12600
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(dict(stage='stage4_before',utc=now.isoformat()))+'\n')
 counts=collections.Counter();lib=C.CDLL(str(G/'check919.dylib'));lib.warmcheck919.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p];routes=list(itertools.permutations(range(6)));cache={};rebuilt={}
 for stage in ['pilot','gate']:
  if not (R/f'{stage.upper()}_SEAL.json').exists():continue
  seal=read(R/f'{stage.upper()}_SEAL.json');manifest=read(G/f'{stage}_INPUTS.json');assert len(manifest)==len(seal['outputs']) and sha(G/f'{stage}_INPUTS.json')==seal['manifest_sha256'];graded=read(G/f'{stage}_graded_rows.json');recounts=[];faults=[]
  for mr,sr in zip(manifest,seal['outputs']):
   case=mr['case'];ip=G/mr['path'];op=G/f'{stage}_outputs/{case}.json';ap=G/f'{stage}_sealed_answers/{case}.json';assert sha(ip)==mr['sha256'] and sha(ap)==mr['answer_sha256'] and sha(op)==sr['sha256'];q=read(ip);o=read(op);answer=read(ap);p=answer['packet'];A=q['A'];assert len(q['searches'])==len(o['searches']);sources={}
   for h,s in zip(q['searches'],o['searches']):
    assert h['id']==s['id'] and hashlib.sha256(canon(h).encode()).hexdigest()==s['input_sha256'];known=h.get('known');currentA=h.get('A',A);cipher=np.asarray(sum(q['ciphertext'],[]),np.int32);kn=None if known is None else np.asarray(known,np.int32)
    cachekey=(currentA,tuple(cipher[x+j] for j in range(4) for x in OFF),tuple(known[x+j] for j in range(4) for x in OFF) if known is not None else None)
    if cachekey not in cache:
     labels=np.empty(720*6806*3,np.int32);n=lib.warmcheck919(cipher.ctypes.data,None if kn is None else kn.ctypes.data,currentA,labels.ctypes.data);cache[cachekey]=labels[:3*n].reshape(-1,3).tolist();counts['independent_warmup_enumerations']+=1
    assert s['labels']==cache[cachekey]
    expected=sum(math.comb(currentA+5-sum(x>y for x,y in zip(routes[r],routes[r][1:])),6) for r,m,off in s['labels']);assert s['expected_words']==expected and (s['capped'] or s['tested_words']==expected);assert s['tested_words']<=expected
    assert len(s['hits'])==s['count'];seen=set()
    for hit in s['hits']:
     k=hit['key'];keystr=canon(k);assert keystr not in seen;seen.add(keystr);assert k['A']==currentA and len(k['w'])==6 and all(0<=v<currentA for v in k['w']) and 0<k['mul']<83 and 0<=k['off']<83
     pt=PH.physical(q['ciphertext'],k,True);assert pt==hit['plaintext'] and PH.physical(pt,k)==q['ciphertext'];flat=sum(pt,[])
     if known is not None:assert all(v<0 or flat[i]==v for i,v in enumerate(known))
     if 'offsetword' in h:assert any(pt[0][j:j+len(h['offsetword'])]==h['offsetword'] for j in range(16))
     counts['physical_key_reencryptions']+=1
    sources[h['id']]=s;counts['search_counts_recounted']+=1;counts['exhausted_searches']+=not s['capped'];counts['capped_searches']+=s['capped']
   ns=LS if stage=='pilot' else [q['base_length']]
   for n in ns:
    for shape in (['OPEN','OPEN_SHARED'] if stage=='pilot' else ['OPEN']):
     bodies=[0] if shape=='OPEN' else [b for b in range(9) if b==0 or n<=(24 if b<3 else 2)]
     for j,crib in enumerate(q['menu']):
      s=sources[f'menu{j}'];hs=[hit for hit in s['hits'] if all(hit['plaintext'][b][:n]==crib[:n] for b in bodies)];is_true=p['kind']=='PLANT' and j==answer['true_index'];correct=max([sum(x==y for x,y in zip(sum(h['plaintext'],[]),sum(p.get('plaintext',[]),[]))) for h in hs]+[0]);row=next(x for x in graded['rows'] if x['case']==case and x['L']==n and x['shape']==shape and x['menu_index']==j)
      passed=not s['capped'] and ((len(hs)==1 and correct>=1007) if is_true else not hs);assert row['count']==len(hs) and row['correct']==correct and row['pass_record']==passed and row['capped']==s['capped'];recounts.append(row);counts['derived_rows_rebuilt']+=1
   if stage=='pilot' and p['kind']=='PLANT':
    for name in ['one_character_fault','off_by_one_fault','wrong_alphabet_fault']:
     s=sources[name];passed=not s['capped'] and s['count']==0;row=next(x for x in graded['details'] if x['case']==case and x['control']==name);assert row['passed']==passed;faults.append(row)
    s=sources['offset'];offset=answer['offset'];crib=p['plaintext'][0][offset:offset+48]
    for n in LS:
     hs=[hit for hit in s['hits'] if any(hit['plaintext'][0][j:j+n]==crib[:n] for j in range(16))];row=next(x for x in graded['details'] if x['case']==case and x['control']=='OFFSET' and x['L']==n);assert row['count']==len(hs) and row['capped']==s['capped'];counts['offset_rows_rebuilt']+=1
   if p['kind']=='759':
    parent=answer['parent']['ciphertext'];per=p['receipt']['permutation']
    for b in range(9):
     before=parent[b];after=q['ciphertext'][b];assert collections.Counter(before)==collections.Counter(after) and all(x!=y for x,y in zip(after,after[1:]))
     for j in range(LENS[b]):
      at=OFF[b]+j
      if p['fixed'][at]:assert after[j]==before[j]
      elif p['mask'][at]:assert after[j]==per[before[j]]
    counts['null_preservation_packets']+=1
  report=read(R/f'{stage.upper()}.json');labels={}
  for A in [27,30]:
   if stage=='pilot':
    possible=[]
    for n in LS:
     rs=[x for x in recounts if x['A']==A and x['shape']=='OPEN' and x['L']==n];tr=[x for x in rs if x['kind']=='PLANT' and x['true_crib']];wr=[x for x in rs if x['kind']=='PLANT' and not x['true_crib']];nu=[x for x in rs if x['kind']=='759'];ok=len(tr)==4 and len(wr)==12 and len(nu)==16 and all(x['pass_record'] for x in rs) and all(x['passed'] for x in faults if x['A']==A and x['control']=='one_character_fault')
     assert report['alphabets'][str(A)]['rungs'][LS.index(n)]['separates']==ok
     if ok:possible.append(n)
    n=min(possible) if possible else None;failed=any(not x['passed'] for x in faults if x['A']==A);label='FAILED_CONTROL' if failed else 'CRIB_WALL' if n is None else 'CRIB_NEEDS_L' if n>24 else 'PILOT_PASSES';assert report['alphabets'][str(A)]['Lstar']==n and report['alphabets'][str(A)]['label']==label;labels[str(A)]=dict(label=label,Lstar=n)
   else:
    rs=[x for x in recounts if x['A']==A];tr=[x for x in rs if x['kind']=='PLANT' and x['true_crib']];other=[x for x in rs if not(x['kind']=='PLANT' and x['true_crib'])];success=sum(x['pass_record'] for x in tr);ok=len(tr)==4 and success>=3 and all(x['pass_record'] for x in other) and all(sum(y['count']>0 for y in rs if y['case']==x['case'])==1 for x in tr if x['pass_record']);assert report['alphabets'][str(A)]['pass_gate']==ok;labels[str(A)]=dict(label='CRIB_GATE_PASSES' if ok else report['alphabets'][str(A)]['label'],Lstar=tr[0]['L'] if tr else None,plants_success=success)
  rebuilt[stage]=labels
 for freeze in ['CRIB_FREEZE.json','GATE_FREEZE.json']:
  if not (R/freeze).exists():continue
  for p,h in read(R/freeze)['files'].items():assert sha(ROOT/p)==h,('PIN_CHANGED',p)
 write(R/'RECHECK.json',dict(passed=True,counts=dict(counts),rebuilt_labels=rebuilt,seconds=time.monotonic()-t,scope='All saved consistent keys physically re-encrypted; independent exhaustive warmup survivor sets and combinatorial stable-order coverage counts; all serialized consistent-key counts and labels rebuilt. Rejected keyword paths are not independently re-exhausted.'))
 ledger=R/'MACHINE.jsonl';used=sum(json.loads(line)['seconds'] for line in ledger.read_text().splitlines());secs=time.monotonic()-t;assert used+secs<=2700
 with ledger.open('a') as f:f.write(canon(dict(stage='stage4_independent_check',seconds=secs,total_seconds=used+secs))+'\n')
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(dict(stage='stage4_complete',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),passed=True))+'\n')
 print(canon(dict(passed=True,counts=dict(counts),rebuilt_labels=rebuilt,seconds=secs)),flush=True)
if __name__=='__main__':run()
