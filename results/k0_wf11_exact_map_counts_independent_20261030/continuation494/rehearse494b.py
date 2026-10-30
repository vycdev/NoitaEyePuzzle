#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,sys,subprocess,shutil,importlib.util
P=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('route',P/'route494b.py');q=importlib.util.module_from_spec(s);s.loader.exec_module(q)
def build(d):
 d.mkdir(parents=True,exist_ok=True);records={'pilot':[],'samples':[]}
 for n,A in [(3,2),(4,2),(4,3),(5,2),(5,3)]:
  r=tuple(range(A));identity=tuple(range(n));u=tuple(identity for _ in range(A));k=0
  for x in r+sum(u,()):k=k*n+x
  sig=q.m.physical((r,u),n);(d/f'K{n}_{A}.tsv').write_text(f'{k}\t0\n')
  records['pilot' if n<5 else 'samples'].append({'N':n,'A':A,'exact_signatures':[[k,0,sig]],'duplicate_witness_keys':0,'full':False})
 for name,recs in records.items():(d/(name+'.json')).write_text(json.dumps({'physical':recs}))
 (d/'probes.json').write_bytes(subprocess.check_output([sys.executable,str(P/'probe494b.py')]))
 e=q.envelope(q.report(d));(d/'report.json').write_text(json.dumps(e,sort_keys=True));assert q.validate(e,d)
 return e
base=P/'generated'/'rehearsal';a=base/'first';b=base/'rebuild'
if base.exists():shutil.rmtree(base)
x=build(a);y=build(b);assert x==y
for f in a.iterdir():assert f.read_bytes()==(b/f.name).read_bytes()
false=json.loads((a/'report.json').read_text());false['report']['cells'][0]['maps']=2;false=q.envelope(false['report']);assert not q.validate(false,a)
raw=json.loads((a/'probes.json').read_text());raw['N83']['26']['affine'][0][2]^=1;(a/'probes.json').write_text(json.dumps(raw))
try:q.report(a);raise RuntimeError('false probe accepted')
except AssertionError:pass
print(json.dumps({'full_serialized_route_fixture':True,'independent_empty_rebuild':True,'rehashed_false_numerical_report_detected':True,'false_probe_detected':True}))
