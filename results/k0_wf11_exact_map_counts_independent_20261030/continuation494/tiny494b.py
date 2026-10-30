#!/Users/vycdev/eyeloop/venv/bin/python
import itertools,json,pathlib,sys,importlib.util
P=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('route',P/'route494b.py');q=importlib.util.module_from_spec(s);s.loader.exec_module(q)
perms=list(itertools.permutations(range(3)))
def parity(p):return sum(p[i]>p[j] for i in range(3) for j in range(i+1,3))%2
def encode(r,u):
 z=0
 for v in r+sum(u,()):z=z*3+v
 return z
physical={};labels={}
for r in itertools.permutations(range(3),2):
 for u in itertools.product(perms,repeat=2):
  if parity(u[0])!=parity(u[1]) or any(u[a][r[b]]==r[a] for a in range(2) for b in range(2)):continue
  k=encode(r,u);sig=q.m.physical((r,u),3);physical[k]=sig;labels[k]=sig
assert len(physical)==12 and len(set(physical.values()))==12
rows=q.loadclasses(pathlib.Path(sys.argv[1]));assert q.check_partition(rows,labels)
# Same report-consumer implementation must reject self-rehashed changed numerical output.
result={'keys':len(physical),'maps':len(set(physical.values()))};assert q.verify_envelope(q.envelope(result),result)
assert not q.verify_envelope(q.envelope({'keys':12,'maps':11}),result)
print(json.dumps({'explicit_keys':12,'explicit_maps':12,'full_physical_partition':True,'report_consumer_corruption_detected':True}))
