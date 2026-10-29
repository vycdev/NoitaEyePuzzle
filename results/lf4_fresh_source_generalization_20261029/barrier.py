import json,random,hashlib,importlib.util,time,copy
from pathlib import Path
import run,pipeline,counts,instrument,detector_audit
O=Path(__file__).resolve().parent;G=O/'generated'
def mixed():
 r=random.Random(341000001); L=run.LENGTHS;a=[]
 for i in range(L[0]):
  v=r.randrange(83)
  while a and a[-1]==v:v=r.randrange(83)
  a.append(v)
 b=a[:24]
 for i in range(24,L[1]):
  match=26<=i<28 or 31<=i<44 or 47<=i<64
  v=a[i] if match and i<len(a) else (a[i]+17)%83 if i<len(a) else r.randrange(83)
  if not match:
   while v==b[-1] or (i<len(a) and (v==a[i] or (i+1<len(a) and v==a[i+1]))):v=(v+1)%83
  assert v!=b[-1];b.append(v)
 S=[a,b]
 for n in L[2:]:
  z=[]
  while len(z)<n:
   v=r.randrange(83)
   if (not z and v==a[0]) or (z and v==z[-1]):continue
   z.append(v)
  S.append(z)
 return S
def bad(path,expected,fam,records):
 path.write_text(''.join(json.dumps(x)+'\n' for x in records))
 try:run.checked(path,expected,fam)
 except (ValueError,AssertionError,KeyError):return True
 raise AssertionError('bad record accepted')
def main():
 run.clock('barrier_start');started=time.monotonic();out={'machine':instrument.test(),'counts':counts.test(),'detector':detector_audit.test()}
 fixture=run.packet('contiguous',341000000,'en',0);S=fixture['arms']['LF4']['S'];assert run.packet('contiguous',341000000,'en',0)==fixture and run.packet('contiguous',341000002,'en',0)!=fixture
 # Independent pinned reference for integer structural counts.
 p=run.R/'results/canonical_saved_card_census_20261029/counters.py';pins=json.loads((O/'INPUTS.json').read_text())['paths'];pin=next(x for x in pins if x['path']==str(p));assert hashlib.sha256(p.read_bytes()).hexdigest()==pin['sha256'];spec=importlib.util.spec_from_file_location('ref',p);ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
 H=detector_audit.fast([S])[0];a=pipeline.evaluate(S,H);b=ref.structure_count(S,H);assert all(a[k]==b[k] for k in list(pipeline.LIMIT)+['triangle_failures','hits','joint']);out['independent_floor_audit']=True
 # Actual full-size disk exporter, including mixed key lengths; self comparison.
 M=mixed();hist=counts.check(M)['run_histogram'];assert all(k in hist for k in (2,13,17)),hist
 g={'trial':341000000,'language':'en','family':'contiguous','book':1400,'arms':{a:{'S':M} for a in run.ARMS}}
 path=G/'fixture_closed.jsonl';pipeline.create([g],path,True);expected=run.ids('contiguous',341000000,2)[:1];rows=run.checked(path,expected,'contiguous');sg=pipeline.signs(rows);assert sg['ties']==1 and sg['decreases']==sg['increases']==0
 records=[json.loads(s) for s in path.read_text().splitlines()];bp=G/'bad.jsonl';reject=[]
 for name,arr in [('missing',records[:-1]),('duplicate',records+[records[0]])]:
  assert bad(bp,expected,'contiguous',arr);reject.append(name)
 for name,mutate in [('counts',lambda q:q['metrics']['returns'].__setitem__('S2',q['metrics']['returns']['S2']+1)),('family',lambda q:q.__setitem__('family','markov'))]:
  arr=copy.deepcopy(records);mutate(arr[0]['row']);arr[0]=pipeline.seal(arr[0]['row']);assert bad(bp,expected,'contiguous',arr);reject.append(name)
 # Faults traverse the actual disk finalizer with freshly rehashed measurements.
 # A free-site substitution preserves fixed and block positions but breaks its histogram.
 q=next(x for x in records if x['row']['control'] and x['row']['arm']=='LF4')['row'];base0=next(x['row'] for x in records if not x['row']['control'] and x['row']['arm']=='LF4');fixed0,blocks0=__import__('block_null').masks(base0['S'],base0['H'])
 def put_fault(mutator):
  arr=copy.deepcopy(records);ix=next(i for i,x in enumerate(arr) if x['row']['control'] and x['row']['arm']=='LF4');row=arr[ix]['row'];mutator(row['S']);row['H']=detector_audit.fast([row['S']])[0];row['metrics']=pipeline.metrics(row['S'],row['H']);arr[ix]=pipeline.seal(row);return bad(bp,expected,'contiguous',arr)
 def histfault(T):
  i,k=next((i,k) for i,s in enumerate(T) for k in range(1,len(s)-1) if k not in fixed0[i] and k not in blocks0[i]);v=(T[i][k]+1)%83
  while v in (T[i][k-1],T[i][k+1],T[i][k]):v=(v+1)%83
  T[i][k]=v
 assert put_fault(histfault);reject.append('rehash_histogram_only')
 # Null audit detects block-only and histogram-only violations independently.
 base=next(q['row'] for q in records if not q['row']['control']);null=next(q['row'] for q in records if q['row']['control'] and q['row']['arm']==base['arm']);fixed,blocks=__import__('block_null').masks(base['S'],base['H']);T=copy.deepcopy(null['S']);perm=null['null_info']['permutation'];
 # direct audit faults; mutations are designed to violate just the targeted invariant before the other checks
 t=next(( (i,k) for i,b in enumerate(blocks) for k in b if k not in fixed[i]),None)
 if t:
  i,k=t;T[i][k]=(T[i][k]+1)%83
  try:__import__('block_null').audit(base['S'],T,base['H'],perm)
  except AssertionError:reject.append('block_fault')
  else:raise AssertionError('block fault')
 T=copy.deepcopy(null['S']);T[0][-1]=(T[0][-1]+1)%83
 try:__import__('block_null').audit(base['S'],T,base['H'],perm)
 except AssertionError:reject.append('histogram_fault')
 else:raise AssertionError('histogram fault')
 # Full-size originals with no divergence and no returns go through the finalizer.
 same=[[i%2 for i in range(n)] for n in run.LENGTHS];z={'trial':341000004,'language':'en','family':'contiguous','book':1400,'arms':{a:{'S':same} for a in run.ARMS}};zp=G/'no_divergence.jsonl';pipeline.create([z],zp,False);zr=pipeline.validate(zp,[(341000004,a,False) for a in run.ARMS]);assert all(r['metrics']['returns']['E8'] is None for r in zr) and pipeline.signs(zr)['missing']==1
 # Physical paired reader shift is an instrument example, not a selected source result.
 X=counts.check(fixture['arms']['LF4']['S'])['E8'];Y=counts.check(fixture['arms']['K0']['S'])['E8'];assert X and Y and X[0]*Y[1]!=Y[0]*X[1]
 out['physical_reader_shift']={'LF4':X,'K0':Y};out['no_divergence_disk_missing']=True
 out.update({'full_physical_roundtrip_and_seed_replay':True,'wrong_seed_rejected':True,'mixed_histogram':hist,'full_export_null_records':len(rows),'self_sign':sg,'rejected':reject,'seconds':time.monotonic()-started})
 (O/'BARRIER.json').write_text(json.dumps(out,indent=2)+'\n');run.clock('barrier_checkpoint');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
