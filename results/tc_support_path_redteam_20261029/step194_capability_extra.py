import itertools,json,importlib.util,datetime,time
from pathlib import Path
p=Path('results/tc_support_path_redteam_20261029');spec=importlib.util.spec_from_file_location('independent',p/'step194.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with (p/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'additional_capability_start','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
perms=list(itertools.permutations(range(4)));reads=[0,1]
A=[a for a in perms if all(a[x]!=reads[0] for x in reads)];B=[b for b in perms if all(b[x]!=reads[1] for x in reads)];a,b=next((a,b) for a in A for b in B if m.compose(a,b)!=m.compose(b,a));acts=[a,b];d=[1,0,2,3];curve,plateau,comps=m.law(d,acts,reads);words=0
for n in range(1,9):
 hits=0
 for w in itertools.product(range(2),repeat=n):
  l=list(range(4));r=d[:]
  for x in w[:-1]:l=m.compose(l,acts[x]);r=m.compose(r,acts[x])
  hits+=l[reads[w[-1]]]==r[reads[w[-1]]];words+=1
 assert abs(hits/2**n-curve[n-1])<1e-12
res={'status':'PASS','universal_no_double':True,'actions':acts,'readers':reads,'noncommuting':True,'words_through_length_8':words,'components':comps,'plateau':plateau}
(p/'CAPABILITY_EXTRA.json').write_text(json.dumps(res,indent=2)+'\n')
with (p/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'additional_capability_end','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
print(res)
