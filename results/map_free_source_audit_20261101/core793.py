print('793_CORE_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *

def run():
 clock('ancestry_core_before');assert read(D/'VALIDATION.json')['status']=='PASS'
 groups={};sources=0;runs=0
 with (G/'ancestry_native24_cores.jsonl').open('w') as out:
  for source,summary in itertools.zip_longest(rows(G/'rejected_sources.jsonl'),rows(G/'rejected_ancestry.jsonl')):
   assert source is not None and summary is not None
   q=source['source'];pt=q['pt'];tags=[]
   for i,p in enumerate(pt):
    side=[]
    for t in range(len(p)):
     if t<=OPEN[i]:side.append(('opening',None,None,None))
     else:
      op=next((o for o in q['plan'] if o['body']==i and o['start']<=t<o['end']),None)
      if op is None or op['donor'] is None:side.append(('filler',None,None,None))
      else:side.append(('donor',op['donor'],t-op['start'],q['passageTrace'][op['donor']]['at']+t-op['start']))
    tags.append(side)
   reports=[]
   for saved in summary['runs']:
    i,j,a,b=saved['run'];sequence=[]
    for t in range(a,b):
     x,y=tags[i][t],tags[j][t];assert pt[i][t]==pt[j][t]
     if x[0]==y[0]=='opening':role='opening'
     elif x[0]==y[0]=='donor':role='donor' if x[1:3]==y[1:3] else 'donor-overlap' if x[3]==y[3] else 'mixed'
     elif x[0]==y[0]=='filler':role='filler'
     else:role='mixed'
     sequence.append(role)
    assert dict(collections.Counter(sequence))==saved['position_causes']
    maximum={k:0 for k in ['opening','donor','donor-overlap','filler','mixed']}
    for role,items in itertools.groupby(sequence):maximum[role]=max(maximum[role],len(list(items)))
    cores=[k for k,n in maximum.items() if n>=24]
    first='donor' if 'donor' in cores else 'donor-overlap' if 'donor-overlap' in cores else 'filler' if 'filler' in cores else 'opening' if 'opening' in cores else 'mixed-only'
    reports.append(dict(run=saved['run'],maximal_same_role_lengths=maximum,native24_cores=cores,first_sufficient_core=first,donor_positions=sum(x=='donor' for x in sequence),total_positions=len(sequence)))
   for scope in ['all',summary['language'],'book'+str(summary['book'])]:
    key='/'.join([summary['stage'],summary['law'],scope]);g=groups.setdefault(key,dict(sources=0,runs=0,native24_core_multilabel=collections.Counter(),first_sufficient_core=collections.Counter(),sources_with_donor24=0,donor_positions=0,total_positions=0))
    g['sources']+=1;g['runs']+=len(reports);g['sources_with_donor24']+=any('donor' in r['native24_cores'] for r in reports)
    for r in reports:
     g['native24_core_multilabel'].update(r['native24_cores']);g['first_sufficient_core'][r['first_sufficient_core']]+=1;g['donor_positions']+=r['donor_positions'];g['total_positions']+=r['total_positions']
   out.write(canon(dict(stage=summary['stage'],law=summary['law'],trial=summary['trial'],runs=reports))+'\n');sources+=1;runs+=len(reports)
 save('ANCESTRY_CORES.json',dict(status='COMPLETE',sources=sources,runs=runs,groups=groups,scope='Descriptive native24 sufficient subruns, computed after the main census; not a new selected cutoff or a counterfactual source law.',conventions=dict(core='At least24 uninterrupted same-clock equal positions with the same ancestry role.',multilabel='A run can have several sufficient role cores.',first_sufficient_core='Fixed explanatory priority donor, donor-overlap, filler, opening; mixed-only if no single role supplies24. This differs from leftmost-position first_cause in ANCESTRY.json.',filler_extension='A run can be literally mixed while containing a donor-only24 core; word-boundary spaces often extend copied phrases.'),clock=clock('ancestry_core_after')))
 print(canon({k:v for k,v in groups.items() if k.endswith('/all')}),flush=True)
if __name__=='__main__':run()
