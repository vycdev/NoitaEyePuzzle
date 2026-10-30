#!/Users/vycdev/eyeloop/venv/bin/python
import json,sys,pathlib,hashlib,collections,importlib.util,subprocess
P=pathlib.Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('audit494b',P/'audit494b.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
def partition(labels):
 d=collections.defaultdict(set)
 for k,c in labels.items():d[c].add(k)
 return frozenset(frozenset(s) for s in d.values())
def check_partition(a,b):return set(a)==set(b) and partition(a)==partition(b)
def loadclasses(path):
 rows={}
 for line in path.read_text().splitlines():
  k,c=map(int,line.split());assert k not in rows,'duplicate key';rows[k]=c
 return rows
def check_physical(rows,record,n,A):
 forward={};reverse={}
 for key,klass,sig in record['exact_signatures']:
  assert rows[key]==klass
  sig=tuple(tuple(tuple(pair) for pair in row) for row in sig)
  assert m.physical(m.unpack(key,n,A),n)==sig
  assert forward.setdefault(klass,sig)==sig
  assert reverse.setdefault(sig,klass)==klass
 return len(forward)
def report(d):
 d=pathlib.Path(d);cells=[]
 for n,A in [(3,2),(4,2),(4,3),(5,2),(5,3)]:
  rows=loadclasses(d/f'K{n}_{A}.tsv');sizes=collections.Counter(rows.values())
  cell={'N':n,'A':A,'coordinate_keys':len(rows),'maps':len(sizes),'class_size_histogram':{str(k):v for k,v in sorted(collections.Counter(sizes.values()).items())}}
  p=json.loads((d/('pilot.json' if n<5 else 'samples.json')).read_text());rec=next(x for x in p['physical'] if x['N']==n and x['A']==A)
  cell.update({'physical_keys':len(rec['exact_signatures']),'physical_classes':check_physical(rows,rec,n,A),'duplicate_witness_keys':rec['duplicate_witness_keys'],'physical_full':rec['full']})
  cells.append(cell)
 probes=json.loads((d/'probes.json').read_text()); regenerated=json.loads(subprocess.check_output([sys.executable,str(P/'probe494b.py')],text=True));assert probes==regenerated;wf=[]
 for n in range(4,13):
  x=probes['small'][str(n)];wf.append({'N':n,'legal':x['legal'],'words':len(x['words']),'violations':x['violations'],'readers':x['readers']})
 assert [x['legal'] for x in wf]==[False,False]+[True]*7
 large={}
 for A in (26,29):
  x=probes['N83'][str(A)];assert len({tuple(z[2:]) for z in x['affine']})==6806
  assert len(x['selectors'])==A-3
  for s in x['selectors']:
   assert s['generator_action']!=s['inverse_action'] and s['generator_output']!=s['inverse_output']
  large[str(A)]={'affine_pairs':len(x['affine']),'selectors':len(x['selectors']),'maps':str(6806*2**(A-3))}
 return {'cells':cells,'WF_small':wf,'WF_N83':large}
def envelope(x):return {'report':x,'sha256':hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()}
def verify_envelope(e,expected):return e==envelope(expected)
def validate(e,d):return verify_envelope(e,report(d))
def controls():
 assert m.controls()
 a={0:0,1:0,2:1,3:1};b={0:0,1:1,2:0,3:1}
 assert len(partition(a))==len(partition(b)) and not check_partition(a,b)
 assert check_partition(a,{0:9,1:9,2:8,3:8})
 # Exercise the actual loader's duplicate-key rejection on a serialized file.
 f=P/'generated'/'control_duplicate.tsv';f.parent.mkdir(exist_ok=True);f.write_text('1\t0\n1\t0\n')
 try:loadclasses(f);raise RuntimeError('duplicate accepted')
 except AssertionError:pass
 f.unlink()
 # Exercise physical comparison in both split and merge directions.
 r=(0,1);u=((1,2,0),(1,2,0));v=((1,2,0),(2,0,1))
 k1=0
 def enc(key,n):
  z=0
  for x in key[0]+sum(key[1],()):z=z*n+x
  return z
 k1=enc((r,u),3);k2=enc((r,v),3);s1=m.physical((r,u),3);s2=m.physical((r,v),3);assert s1!=s2
 for rows,recs in [({k1:0,k2:0},[[k1,0,s1],[k2,0,s2]]),({k1:0,k2:1},[[k1,0,s1],[k2,1,s1]])]:
  try:check_physical(rows,{'exact_signatures':recs},3,2);raise RuntimeError('bad physical accepted')
  except AssertionError:pass
 # The report consumer compares semantics, not a self-consistent hash.
 fake=envelope({'x':1});fake['report']={'x':2};fake=envelope(fake['report']);assert not verify_envelope(fake,{'x':1})
 return {'same_count_wrong_partition':True,'duplicate_serialized_key':True,'physical_split_merge':True,'self_rehashed_false_report':True,'unit_controls':m.controls()}
if __name__=='__main__':
 if sys.argv[1]=='controls':print(json.dumps(controls(),indent=2))
 elif sys.argv[1]=='report':print(json.dumps(envelope(report(sys.argv[2])),sort_keys=True,indent=2))
 elif sys.argv[1]=='verify':
  d=pathlib.Path(sys.argv[2]);e=json.loads((d/'report.json').read_text());assert validate(e,d);print('verified')
 else:raise ValueError(sys.argv[1])
