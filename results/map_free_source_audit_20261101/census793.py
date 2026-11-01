print('793_CENSUS_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
from observer793 import observe,violations

def new_group():
 return dict(n=0,attempts=0,rejected=0,s0=dict(A=0,terms=collections.Counter(),joint_terms=collections.Counter(),histogram=collections.Counter(),scalar={k:collections.Counter() for k in ['R','J','M','largest']}),s3=dict(A=0,terms=collections.Counter(),joint_terms=collections.Counter(),histogram=collections.Counter(),scalar={k:collections.Counter() for k in ['R','J','M','largest']}))

def add(g,r):
 g['n']+=1;g['attempts']+=r['attempts'];g['rejected']+=r['attempts']-1
 for s in [0,3]:
  c=r['s'+str(s)];e=event(c,s);a=g['s'+str(s)];a['A']+=e.pop('A');a['terms'].update({k:int(v) for k,v in e.items()});a['joint_terms'].update([''.join(str(int(e[k])) for k in ['M12','largest5','R_band','J_band'])]);a['histogram'].update(c['histogram'])
  for k in a['scalar']:a['scalar'][k].update([str(c[k])])

def render(groups):
 lines=['|law|accepted|proposals|rejected|A0|A3|acceptance cost bits/source|','|---|---:|---:|---:|---:|---:|---:|']
 for key,g in sorted(groups.items()):
  if not key.endswith('/all'):continue
  lines.append('|'+ '|'.join(map(str,[key[:-4],g['n'],g['attempts'],g['rejected'],g['s0']['A'],g['s3']['A'],format(-math.log2(g['n']/g['attempts']),'.9f')]))+'|')
 return '\n'.join(lines)+'\n'

def initial_trial(slot,li,ordinal):
 t=781000000+slot*60000000+li*4000000+ordinal*1024
 while (t%9<3)!=(slot==0):t+=1
 return t

def run():
 clock('stage2_before');assert read(D/'PILOT.json')['status']=='PASS'
 laws=['BASELINE']+[q['id'] for q in read(HIST/'CATALOG.json')['laws']]
 books=read(D/'INPUT_ALLOWLIST.json')['books'];book_order=[b['book'] for b in books]
 groups=collections.defaultdict(new_group);identifiers=set();jobs=[];mismatches=[];n=0;checks=0
 historical_manifest={x['path']:x for x in read(HIST/'GENERATED_MANIFEST.json')['files']}
 for part in range(2):
  for name in [f'sources{part}.jsonl',f'census{part}.jsonl']:
   pin=historical_manifest['generated/'+name];assert sha(BULK/name)==pin['sha256'] and (BULK/name).stat().st_size==pin['bytes']
 with (G/'independent_census.jsonl').open('w') as out:
  for slot in range(2):
   count=collections.Counter()
   sentinel=object()
   for q,z in itertools.zip_longest(rows(BULK/f'sources{slot}.jsonl'),rows(BULK/f'census{slot}.jsonl'),fillvalue=sentinel):
    assert q is not sentinel and z is not sentinel
    law=q['law'];identity=(slot,law,q['ordinal']);assert identity not in identifiers;identifiers.add(identity)
    assert q['slot']==slot and q['trial']==z['trial'] and q['ordinal']==z['ordinal'] and q['book']==z['book']==book_order[q['trial']%9]
    assert q['language']==z['language']==('en' if slot==0 else 'fi')
    assert list(map(len,q['pt']))==L and opening(q['pt'])==PREFIX
    assert digest(q['pt'])==q['source_hash']==z['source_hash'] and digest(q)==z['object_hash']
    assert q['attempts']==len(q['dropped'])+1==z['attempts'] and q['dropped']==z['dropped']
    assert not violations(q['pt'])
    t=initial_trial(slot,laws.index(law),q['ordinal'])
    for di,drop in enumerate(q['dropped']):
     assert drop['trial']==t
     if law in SELECTED:jobs.append(dict(stage='census',law=law,slot=slot,ordinal=q['ordinal'],drop_index=di,trial=t,book=book_order[t%9],language=q['language'],expected_hash=drop['source_hash'],expected_violations=drop['violations']))
     t+=1
     while (t%9<3)!=(slot==0):t+=1
    assert t==q['trial']
    r={k:q[k] for k in ['law','slot','ordinal','trial','book','language','attempts','source_hash']}
    for s in [0,3]:
     c=observe(q['pt'],s);r['s'+str(s)]=c;want=z['s'+str(s)]
     hw=sorted([[h[k] for k in ['i','j','offset','start','end']] for h in want['windows']])
     for k in ['R','J','M','largest','histogram']:
      if c[k]!=want[k]:mismatches.append(dict(identity=identity,settling=s,field=k,got=c[k],saved=want[k]))
     if c['windows']!=hw:mismatches.append(dict(identity=identity,settling=s,field='windows',got=c['windows'],saved=hw))
     checks+=6
    for key in [law+'/all',law+'/'+q['language'],law+'/book'+str(q['book'])]:add(groups[key],r)
    out.write(canon(r)+'\n');count[law]+=1;n+=1
    if n%2048==0:clock('stage2_census_progress',sources=n)
   assert count==collections.Counter({law:1024 for law in laws}),count
   saved=read(HIST/f'CENSUS_COUNTS_PART{slot}.json')
   for c in saved['cells']:
    g=groups[c['law']+'/'+c['language']];assert (g['n'],g['attempts'],g['rejected'])==(c['accepted'],c['attempts'],c['source_drops'])
 assert n==26624
 # Only now compare totals to historical summaries; no rate controls the scan.
 brief=read(HIST/'CENSUS_BRIEF.json')['laws'];reconciled=[]
 for law in laws:
  g=groups[law+'/all'];b=brief[law]
  assert g['n']==2048
  for s in [0,3]:
   if g['s'+str(s)]['A']!=b['A'+str(s)]['k']:mismatches.append(dict(law=law,settling=s,field='A',got=g['s'+str(s)]['A'],saved=b['A'+str(s)]['k']))
   for k,v in g['s'+str(s)]['terms'].items():assert v==b['term'+str(s)][k]['k']
  reconciled.append(dict(law=law,n=g['n'],proposals=g['attempts'],rejected=g['rejected'],A0=g['s0']['A'],A3=g['s3']['A']))
 save('CENSUS.json',dict(status='SOURCE_NUMERIC_FAULT' if mismatches else 'REPLICATED',sources=n,field_comparisons=checks,mismatches=mismatches,groups=groups,reconciled=reconciled,source_unit='original census source, no machine copies',scope='accepted saved sources only; no cipher or family test'))
 (D/'CENSUS.md').write_text(render(groups))
 save('CENSUS_REJECTION_JOBS.json',dict(count=len(jobs),jobs=jobs),G)
 save('STAGE2_CENSUS_CHECKPOINT.json',dict(clock=clock('stage2_census_after'),sources=n,selected_rejections=len(jobs),mismatches=len(mismatches)))

if __name__=='__main__':run()
