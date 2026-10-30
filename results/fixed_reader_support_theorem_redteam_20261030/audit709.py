#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,importlib.util,collections
p=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('work',p/'enumerate709.py'); w=importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
load=lambda f: json.loads((p/f).read_text())
rows=[json.loads(x) for x in (p/'generated/rows.jsonl').read_text().splitlines()]
pilot=load('PILOT.json'); x=pilot['first_returning_witness']; assert w.third(x['U'],x['r'],x['a'],x['b'],x['L'])[-1]==x['physical']==False
supp=next(x for x in rows if x['n']==3 and x['A']==2 and x['physical']); assert w.third(supp['U'],supp['r'],supp['a'],supp['b'],supp['L'])[-1]
m=load('TRANSPOSITIONS.json')
for name,x in m['witnesses'].items():
 u=[w.comp(x['S'],x['T0']),w.comp(x['S'],x['T1'])]; rel=w.comp(w.inv(x['T0']),x['T1']); support=sum(i!=v for i,v in enumerate(rel)); assert support==x['support']
 if 'L' in x:
  assert w.third(u,(0,1),0,1,x['L'])[-1] and w.reachable(u,(0,1),0,1,x['L'])[0][-1]==x['q']
# Independently reconstruct compact distributions by grouped row scans.
c=load('CENSUS.json')
for key,z in c.items():
 n,a,L=map(int,(key.split('_')[0][1:],key.split('_')[1][1:],key.split('_')[2][1:])); rr=[x for x in rows if (x['n'],x['A'],x['L'])==(n,a,L)]
 assert len(rr)==z['total'] and sum(x['physical'] for x in rr)==z['suppressed']
 assert dict(collections.Counter(str(x['q']) for x in rr))==z['q_sizes']
 assert dict(collections.Counter(str(x['earliest'] or 'none') for x in rr))==z['earliest']
 assert all(x['physical']==x['predicted'] for x in rr)
(p/'WITNESS_AUDIT.json').write_text(json.dumps({'pilot_return_witness_replayed':True,'pilot_suppressed_witness':supp,'transposition_witnesses_replayed':list(m['witnesses']),'independent_census_distributions':len(c)},sort_keys=True,indent=2)+'\n')
