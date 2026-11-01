print('793_ANCESTRY_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
from observer793 import observe,violations,ancestry

def detail(q,run):
 pt=q['pt'];tags=ancestry(pt,q['plan'],OPEN);alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if q['language']=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
 clipped=0
 for op in q['plan']:
  i=op['body'];a=op['start'];b=min(op['end'],len(pt[i]));text=op['text'][:max(0,b-a)]
  assert [alphabet.index(c) for c in text]==pt[i][a:b] if a<len(pt[i]) else not text
  if op['end']>len(pt[i]):clipped+=1
  if op['donor'] is not None:
   trace=q['passageTrace'][op['donor']]
   assert trace['end']-trace['at']==len(op['text'])
   for t in range(a,b):tags[i][t]['public_coordinate']=trace['at']+t-a
 i,j,a=run;b=a+24
 while b<min(len(pt[i]),len(pt[j])) and pt[i][b]==pt[j][b]:b+=1
 causes=[];subtypes=[]
 for t in range(a,b):
  x,y=tags[i][t],tags[j][t];assert pt[i][t]==pt[j][t]
  if x['kind']==y['kind']=='opening':c='opening';sub='both protected opening/fork'
  elif x['kind']==y['kind']=='donor':
   if (x['donor'],x['coordinate'])==(y['donor'],y['coordinate']):c='donor';sub='same declared donor coordinate'
   elif x['public_coordinate']==y['public_coordinate']:c='donor-overlap';sub='different donor IDs, same pinned-book coordinate'
   else:c='mixed';sub='different donor coordinates, accidental literal equality'
  elif x['kind']==y['kind']=='filler':c='filler';sub='private words or unplanned public-passage tail'
  else:c='mixed';sub='/'.join(sorted([x['kind'],y['kind']]))
  causes.append(c);subtypes.append(sub)
 return dict(run=[i,j,a,b],length=b-a,multilabel=sorted(set(causes)),whole_run_cause=causes[0] if len(set(causes))==1 else 'mixed',first_cause=causes[0],position_causes=dict(collections.Counter(causes)),position_subtypes=dict(collections.Counter(subtypes)),unexplained=0,clipped_plan_operations=clipped)

def run():
 clock('stage2_ancestry_before');assert read(D/'PILOT.json')['status']=='PASS' and read(D/'CENSUS.json')['status']=='REPLICATED'
 jobs=read(G/'REJECTION_JOBS.json')['jobs'];counts=collections.Counter();groups={};n=0;windows=0;hash_checks=0;raw=collections.defaultdict(collections.Counter)
 with (G/'rejected_ancestry.jsonl').open('w') as out:
  for job,row in itertools.zip_longest(jobs,rows(G/'rejected_sources.jsonl')):
   assert row is not None and job is not None and row['job']==job
   q=row['source'];assert digest(q['pt'])==q['source_hash']
   if job['expected_hash'] is not None:assert q['source_hash']==job['expected_hash'];hash_checks+=1
   bad=violations(q['pt']);assert bad and bad==row['original_violations']
   if job['expected_violations'] is not None:assert bad==job['expected_violations']
   assert opening(q['pt'])==PREFIX and list(map(len,q['pt']))==L
   reports=[detail(q,r) for r in bad];windows+=len(reports)
   r=dict(**job,source_hash=q['source_hash'],runs=reports,s0=observe(q['pt'],0),s3=observe(q['pt'],3))
   out.write(canon(r)+'\n');n+=1;counts[job['stage']+'/'+job['law']]+=1
   for scope in ['all',job['language'],'book'+str(job['book'])]:
    key='/'.join([job['stage'],job['law'],scope]);g=groups.setdefault(key,dict(proposals=0,runs=0,unexplained=0,first_cause=collections.Counter(),whole_run_cause=collections.Counter(),multilabel=collections.Counter(),position_causes=collections.Counter(),A0=0,A3=0))
    g['proposals']+=1;g['A0']+=event(r['s0'],0)['A'];g['A3']+=event(r['s3'],3)['A'];g['runs']+=len(reports)
    for v in reports:
     g['unexplained']+=v['unexplained'];g['first_cause'][v['first_cause']]+=1;g['whole_run_cause'][v['whole_run_cause']]+=1;g['multilabel'].update(v['multilabel']);g['position_causes'].update(v['position_causes'])
   if n%512==0:clock('stage2_ancestry_progress',sources=n)
 assert n==len(jobs)
 census=read(D/'CENSUS.json');conditioning={}
 for law in SELECTED:
  for scope in ['all','en','fi']+['book'+str(b['book']) for b in read(D/'INPUT_ALLOWLIST.json')['books']]:
   key=law+'/'+scope
   if key not in census['groups']:continue
   accepted=census['groups'][key];rejected=groups.get('census/'+key,dict(proposals=0,A0=0,A3=0))
   N=accepted['n'];R=rejected['proposals'];P=N+R;values={}
   assert P==accepted['attempts'] if scope in ['all','en','fi'] else True
   # Book acceptance strata are by final accepted seed. The sum of attempts
   # attributed to its parent's final book is NOT the proposal book denominator.
   for s in [0,3]:
    a=accepted['s'+str(s)]['A'];b=rejected['A'+str(s)];total=a+b
    assert a*P*N==N*a*P  # The exact identities below are stored as rationals.
    values['s'+str(s)]=dict(accepted_A=a,rejected_A=b,proposed_A=total,proposal_A_rate=[total,P],accepted_A_rate=[a,N],joint_A_and_acceptance=[a,P],identity_left=[a,P],identity_right_factors=[[N,P],[a,N]],acceptance_given_A=[a,total] if total else None,enrichment=(a/N)/(total/P) if total else None)
   conditioning[key]=dict(proposals=P,accepted=N,rejected=R,acceptance=[N,P],proposals_per_accepted=P/N,conditioning_bits_per_source=-math.log2(N/P),values=values)
 main=read(D/'MAIN_SOURCE_COUNTS.json');totalP=sum(x['source_attempts'] for x in main['parts']);totalN=sum(x['accepted_trials'] for x in main['parts']);maincost={}
 for law in SELECTED:
  bad=sum(x['source_failures_by_cell'].get(law,0) for x in main['parts'])
  maincost[law]=dict(proposals=totalP,failed=bad,marginal_pass=totalP-bad,retained_joint_sources=totalN,marginal_conditioning_bits=-math.log2((totalP-bad)/totalP),A_among_discarded_legal='UNAVAILABLE: not regenerated because only recorded bad-law proposals are authorized')
 maincost['joint_all_three']=dict(proposals=totalP,retained=totalN,rejected=totalP-totalN,conditioning_bits=-math.log2(totalN/totalP),scope='conjunction of BASELINE and both selected-law no24 rules, not just a selected law')
 accepted_counts=collections.Counter();main_ids=set()
 with (G/'main_source_identities.jsonl').open('w') as out:
  for slot in range(2):
   for q in rows(BULK/f'main/part{slot}/sources.jsonl'):
    assert q['slot']==slot and q['law'] in ['BASELINE']+SELECTED and q['attempts']==1 and not q['dropped']
    key=(slot,q['ordinal'],q['law']);assert key not in main_ids;main_ids.add(key)
    assert list(map(len,q['pt']))==L and opening(q['pt'])==PREFIX and digest(q['pt'])==q['source_hash'] and not violations(q['pt'])
    accepted_counts[q['law']]+=1;out.write(canon(dict(slot=slot,law=q['law'],ordinal=q['ordinal'],trial=q['trial'],source_hash=q['source_hash'],book=q['book']))+'\n')
 assert accepted_counts==collections.Counter({law:3072 for law in ['BASELINE']+SELECTED})
 save('ANCESTRY.json',dict(status='COMPLETE',rejected_sources=n,forbidden_runs=windows,census_historical_full_hash_checks=hash_checks,counts=counts,groups=groups,conditioning=conditioning,main_conditioning=maincost,main_accepted_source_hash_checks=dict(accepted_counts),conventions=dict(multilabel='Every positional ancestry role occurring anywhere in a maximal forbidden same-clock run; counts can overlap.',first_cause='Role at the leftmost run position; descriptive ordering, not a causal intervention.',whole_run_cause='One positional role throughout, otherwise mixed.',donor_overlap='Distinct declared donor coordinates backed by the same normalized book coordinate.',mixed='Cross-role boundary or equality between distinct donor coordinates; neither is silently credited to a donor.',filler='Private sampled words and unplanned public-passage tails.',opening='Both coordinates in the declared protected opening including first fork.',unexplained='Missing or inconsistent provenance; any nonzero count fails integrity.'),scope='Historical rejected seeds only, no retries or new cohort'))
 save('STAGE2_CHECKPOINT.json',dict(clock=clock('stage2_after'),ancestry='COMPLETE',rejected_sources=n,forbidden_runs=windows,main_accepted_sources=sum(accepted_counts.values())))

if __name__=='__main__':run()
