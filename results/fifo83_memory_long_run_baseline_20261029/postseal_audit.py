#!/usr/bin/env python3
"""Post-seal independent witness and explicit artificial-pipeline audit; no model changes."""
import json,hashlib,pathlib,collections,importlib.util,time
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'
spec=importlib.util.spec_from_file_location('study',P/'study.py'); s=importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
s.clock('before postseal audit')
freeze=json.loads((P/'FREEZE.json').read_text()); assert all(hashlib.sha256((P/n).read_bytes()).hexdigest()==h for n,h in freeze['hashes'].items())
seal=json.loads((P/'CLOSED_SEAL.json').read_text()); assert s.sha(G/'main.jsonl')==seal['sha256']
rows=s.load(G/'main.jsonl'); index={(r['L'],r['g'],r['k'],r['reg'],r['type']):r for r in rows}; ws=json.loads((G/'WITNESSES.json').read_text()); stats=collections.Counter()
for w in ws:
 L,g,k,reg=w['cell']; row=index[L,g,k,reg,'model']; x=s.group(L,g,298200000); sa,sb=row['trace']; d=row['measure']['d']; start=w['start']; length=w['length']
 if start is None: stats['negative']+=1; assert not any(n>=13 for _,n in row['measure']['runs'])
 else:
  assert (start,length) in [tuple(r) for r in row['measure']['runs']] and length>=13
  assert len(w['trace'])==length
  stats['positive']+=1
  for entry in w['trace']:
   i=entry['i']; a,b=sa[i],sb[i]
   assert d+start<=i<d+start+length and row['a'][i]==row['b'][i]
   assert entry['inputs']==[x['left'][i],x[reg][i]] and entry['states']==[a,b]
   assert entry['fifo_equal']==(a[0]==b[0]) and entry['previous_equal']==(a[1]==b[1]) and entry['guards']==[a[2],b[2]]
   for state in (a,b):
    fifo,prev,guard,z,out=state
    assert z==sum(x['c'][j]*(x['q'][t] if t!=-1 else 0) for j,t in enumerate(fifo))%83
    assert guard==int(prev is not None and x['pi'][z]==prev) and out==x['pi'][(z+guard)%83]
  first=w['trace'][0]; stats['onset_fifo_equal']+=first['fifo_equal']; stats['onset_previous_equal']+=first['previous_equal']; stats['onset_guard_equal']+=first['guards'][0]==first['guards'][1]
# Complete-shaped artificial rows; force exact maximal 13 and 17 runs and their broken controls.
base=s.load(G/'rehearsal.jsonl'); results={}
for n in (13,17):
 y=json.loads(json.dumps(base)); r=y[0]; L=r['L']; size=L+65
 a=[i%2 for i in range(size)]; b=a[:]; b[L]=2; b[L+1+n:]=[2+(i%2) for i in range(size-(L+1+n))]
 r['a']=a;r['b']=b;r['measure']=s.direct(a,b)
 assert [n] == [z for _,z in r['measure']['runs'] if z>=n]
 fixture=G/f'postseal_plant_{n}.jsonl'; fixture.write_text(''.join(json.dumps(z,sort_keys=True)+'\n' for z in y)); y=s.load(fixture); r=y[0]; b=r['b']; s.validate(y,298100000,1,artificial=True); c=s.aggregates(y); assert c==s.aggregates(y,True); assert 'any13' in s.render(c)
 b[L+1+n//2]=2; r['measure']=s.direct(a,b); s.validate(y,298100000,1,artificial=True); assert not any(z>=n for _,z in r['measure']['runs'])
 results[str(n)]='full-shaped plant and broken control PASS'
output={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'frozen_hashes':'PASS','closed_hash':'PASS','witnesses':dict(stats),'artificial_pipeline_postseal':results,'caveat':'The pre-main rehearsal reloaded the unmodified full-shaped fixture and the generated report, but did not save and reload the altered artificial plant itself. Exact 13/17-run counter controls passed before main; full-shaped exact plants and clean reload passed only after main. Thus the specified pre-main clean-reload barrier was incomplete and the main is exploratory, not a fully compliant frozen study.'}
(P/'POSTSEAL_AUDIT.json').write_text(json.dumps(output,indent=2,sort_keys=True)+'\n'); s.clock('after postseal audit')
