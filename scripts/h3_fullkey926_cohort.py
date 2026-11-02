"""Fresh synthetic generation and post-seal grading; never imported by workers."""
from h3_fullkey926_native import *
from h3_fullkey926_check import finalize
import h3_fullkey926_physical as physical
PILOT_BOOKS=[161,1342]
GATE_BOOKS=[46,145,55,280]
MACHINE_BOOK=829
ORDER=['PLANT','NONE','PLANT','WORD_SALAD','PLANT','NONE','PLANT','WORD_SALAD','I_ARC']
def different_machine(seed):
 # Byte-identical918 I_ARC law; replace only its basic/path import binding.
 m=types.ModuleType('common918');m.__dict__.update(globals());sys.modules['common918']=m
 return load('h3_nullmachine926',ROOT/'results/small_key_longjob2_20261102/iarc918.py').make_key(seed,27)
def pull_encode(pt,k):
 from h3_fullkey926_check import encrypt
 return encrypt(pt,k)
def prepare(base,mode):
 base=Path(base);mp=base/'MANIFEST.json';fpath=R/('GATE_FREEZE.json' if mode=='gate' else 'PILOT_FREEZE.json');f=read(fpath)
 if mp.exists():
  manifest=read(mp);assert manifest['freeze_sha256']==sha(fpath)
  for row in manifest['rows']:
   assert sha(base/row['input'])==row['input_sha256'] and sha(base/row['truth'])==row['truth_sha256']
  return manifest
 for name,h in f['files'].items():assert sha(ROOT/name)==h,('FROZEN_DEPENDENCY_CHANGED',name)
 books=GATE_BOOKS if mode=='gate' else PILOT_BOOKS
 native=Native();rows=[];plant=0;kinds=ORDER if mode=='gate' else ORDER[:4];seedbase=926600000 if mode=='gate' else 926500000
 for i,kind in enumerate(kinds):
  seed=seedbase+10000*i;k=key(seed+1)
  if kind in ['PLANT','I_ARC']:
   bid=books[plant] if kind=='PLANT' else MACHINE_BOOK;p=natural(27,bid,seed);pt=p['plaintext'];provenance={x:p[x] for x in p if x!='plaintext'}
   if kind=='PLANT':plant+=1
  elif kind=='NONE':pt,attempts=gibbs(27,seed);provenance=dict(seed=seed,attempts=attempts)
  else:pt=salad(27,seed);provenance=dict(seed=seed)
  validate_plan(pt,27)
  if kind=='I_ARC':k=different_machine(seed+1);cipher=pull_encode(pt,k)
  else:cipher=physical.physical(pt,k,'H3')
  case=f'{i:02d}_{kind}';supplied=k['w'][:2] if mode=='pilot' else None;labels,stats=native.labels(cipher)
  inp=dict(case=case,A=27,ciphertext=cipher,labels=labels.tolist(),supplied=supplied);ip=f'inputs/{case}.json';tp=f'sealed_truth/{case}.json'
  write(base/ip,inp);write(base/tp,dict(case=case,kind=kind,plaintext=pt,key=k,provenance=provenance))
  fixed=supplied+[-1]*4 if supplied is not None else [-1]*6
  rows.append(dict(case=case,kind=kind,input=ip,truth=tp,input_sha256=sha(base/ip),truth_sha256=sha(base/tp),total_words=countwords(labels,fixed),full_width_words=countwords(labels,[-1]*6),label_filter=stats))
 manifest=dict(mode=mode,rows=rows,freeze_sha256=sha(fpath),generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),framing='OPENINGS_ONLY_WORD_WINDOWS',blinding='Procedural same-executor separation; numerical workers read ciphertext-only packets, never source seeds/books or truth paths.')
 write(mp,manifest);return manifest
def grade(base,row,output):
 base=Path(base);op=base/'outputs'/f"{row['case']}.json";sp=op.with_suffix('.seal.json');write(op,output);write(sp,dict(output_sha256=sha(op),input_sha256=row['input_sha256'],sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 assert sha(base/row['truth'])==row['truth_sha256'];truth=read(base/row['truth']);inp=read(base/row['input']);best=output['best'];correct=0;diff=[];reencrypt=False
 if best:
  ck=finalize(inp['ciphertext'],best);assert ck['readable'];reencrypt=True;pt=best['plaintext'];correct=sum(a==b for a,b in zip(sum(pt,[]),sum(truth['plaintext'],[])))
  diff=[dict(body=b,position=t,planted=a,recovered=z) for b,(xs,ys) in enumerate(zip(truth['plaintext'],pt)) for t,(a,z) in enumerate(zip(xs,ys)) if a!=z]
 if truth['kind']!='I_ARC':assert physical.physical(truth['plaintext'],truth['key'],'H3')==inp['ciphertext']
 else:assert pull_encode(truth['plaintext'],truth['key'])==inp['ciphertext']
 passed=(reencrypt and correct>=1007) if truth['kind']=='PLANT' else output['accepted_count']==0
 result=dict(case=row['case'],kind=truth['kind'],complete=True,pass_record=passed,correct=correct,characters=1027,exact_plaintext=correct==1027,accepted_count=output['accepted_count'],reencrypt=reencrypt,equivalence_certified=reencrypt and truth['kind']=='PLANT',differences=diff,output_sha256=sha(op),seal_sha256=sha(sp),tested_words=output['tested_words'],seconds=output['seconds'])
 write(base/'grades'/f"{row['case']}.json",result);return result
