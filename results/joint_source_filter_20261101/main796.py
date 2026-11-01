print('796_MAIN_ENTRY',flush=True)
from base796 import *
from production796 import *
from independent796 import ind_aggregate,check_measure,check_attribution
from sourcecheck796 import rebuild

def proposals_from_history():
 book_order=[b['book'] for b in read(D/'INPUT_ALLOWLIST.json')['books']];proposals=[];saved={};original=[]
 for slot in range(2):
  c=read(HIST/f'MAIN_COUNTS_PART{slot}.json');original.append({k:c[k] for k in ['accepted_trials','source_attempts','whole_trial_source_drops','source_failures_by_cell']})
  accepted={}
  for q in rows(BULK/f'main/part{slot}/sources.jsonl'):
   assert q['slot']==slot and q['law'] in LAWS
   key=(slot,q['ordinal'],q['trial'],q['law']);assert key not in saved;saved[key]=q
   accepted.setdefault(q['ordinal'],q['trial']);assert accepted[q['ordinal']]==q['trial']
  drops=collections.defaultdict(list)
  for r in c['dropped']:
   assert r['index']%2==slot,(slot,r['index']);ordinal=r['index']//2;drops[ordinal].append(r)
  assert len(accepted)==c['accepted_trials']
  for ordinal,trial in sorted(accepted.items()):
   attempts=drops.get(ordinal,[])
   assert [r['attempt'] for r in attempts]==list(range(len(attempts)))
   for r in attempts:
    proposals.append(dict(slot=slot,ordinal=ordinal,attempt=r['attempt'],trial=r['trial'],bad_laws=sorted(r['cells']),retained=False))
   proposals.append(dict(slot=slot,ordinal=ordinal,attempt=len(attempts),trial=trial,bad_laws=[],retained=True))
  assert len([r for r in proposals if r['slot']==slot])==c['source_attempts']
 for r in proposals:
  r['book']=book_order[r['trial']%9];r['language']='en' if r['trial']%9<3 else 'fi'
  assert (r['language']=='en')==(r['slot']==0)
 assert len({(r['slot'],r['ordinal'],r['trial']) for r in proposals})==len(proposals)==9652
 return proposals,saved,original

def jobs_for(proposals,saved):
 return [dict(stage='main',law=l,**{k:p[k] for k in ['slot','ordinal','attempt','trial','book','language']},expected_hash=saved.get((p['slot'],p['ordinal'],p['trial'],l),{}).get('source_hash'),expected_bad=l in p['bad_laws'],expected_violations=None) for p in proposals for l in LAWS]

def prepare_jobs(mode):
 clock(mode+'_jobs_before');proposals,saved,original=proposals_from_history()
 if mode=='pilot':
  # Fixed first two attempted proposals and first retained triple in each slot;
  # these are rehearsal fixtures, never a selected source census.
  chosen=[]
  for slot in range(2):
   p=[p for p in proposals if p['slot']==slot];chosen+=p[:2]+[next(r for r in p if r['retained'])]
  # A slot can retain on its first two attempts. Preserve that identity once.
  proposals=list({(p['slot'],p['ordinal'],p['trial']):p for p in chosen}.values())
  save('pilot_proposals.json',proposals,G)
 elif mode=='main':
  assert read(D/'PILOT.json')['pass'];assert read(D/'FREEZE.json')['census_not_started']
  save('proposals.json',proposals,G);save('ORIGINAL_COUNTS.json',original)
 jobs=jobs_for(proposals,saved)
 save(mode+'_jobs.json',dict(books=read(D/'INPUT_ALLOWLIST.json')['books'],jobs=jobs),G)
 clock(mode+'_jobs_after',proposals=len(proposals),source_jobs=len(jobs))

def census_jobs():
 clock('census_jobs_before');assert read(D/'PILOT.json')['pass'];jobs=[];counts=collections.Counter()
 for slot in range(2):
  for q in rows(BULK/f'sources{slot}.jsonl'):
   if q['law'] not in SELECTED:continue
   assert q['slot']==slot and not violations(q['pt']) and digest(q['pt'])==q['source_hash']
   jobs.append(dict(stage='census',slot=slot,ordinal=q['ordinal'],trial=q['trial'],law=q['law'],book=q['book'],language=q['language'],expected_hash=q['source_hash'],expected_bad=False,expected_violations=[]));counts[q['law']]+=1
 assert counts==collections.Counter({l:2048 for l in SELECTED})
 save('census_jobs.json',dict(books=read(D/'INPUT_ALLOWLIST.json')['books'],jobs=jobs),G)
 save('CENSUS_IDENTITIES.json',dict(counts=counts,jobs_sha256=sha(G/'census_jobs.json')))
 clock('census_jobs_after',sources=len(jobs))

def main_analysis():
 clock('stage2_main_before');proposals=read(G/'proposals.json');measured=[];badwitness={}
 # Saved793 bad-law witnesses authenticate run identities, not rejected bytes.
 for r in rows(OLD/'generated/rejected_sources.jsonl'):
  if r['job']['stage']=='main':badwitness[(r['job']['trial'],r['job']['law'])]=r['original_violations']
 n=0;witnesses=0;hashes=0;suffix=0
 with (G/'main_measured.jsonl').open('w') as f:
  for row in rows(G/'main_sources.jsonl'):
   j,q=row['job'],row['source'];m=measure(q)
   assert m['bad_runs']==row['original_violations'] and m['bad']==j['expected_bad']
   if j['expected_hash'] is not None:assert m['source_hash']==j['expected_hash'];hashes+=1
   if (q['trial'],q['law']) in badwitness:assert m['bad_runs']==badwitness[(q['trial'],q['law'])];witnesses+=1
   if q['law'] in SELECTED:assert rebuild(q);suffix+=1
   m.update({k:j[k] for k in ['slot','ordinal','attempt']});measured.append(m);f.write(canon(m)+'\n');n+=1
   if n%3000==0:clock('stage2_main_progress',sources=n)
 joined=join(proposals,measured);summary=aggregate(joined);assert summary==ind_aggregate(joined)
 with (G/'joined_proposals.jsonl').open('w') as f:
  for r in joined:f.write(canon(r)+'\n')
 assert n==28956 and hashes==9216 and witnesses==4293
 assert summary['proposals']==9652 and summary['missing']==0 and summary['patterns'].get('111')==3072
 for law,want in [('CIRCULATION_URN',7985),('RECORD_LEMMA_FIELDS',7026)]:assert summary['groups'][law+'/all/local']['n']==want
 save('FILTER_SUMMARY.json',summary)
 for kind in ['FILTER','PATTERN','RATIO']:
  text=render(kind,summary);(D/(kind+'_TABLE.md')).write_text(text);validate_render(kind,text,ind_aggregate(joined))
 save('STAGE2.json',dict(complete=True,sources=n,proposals=len(joined),retained_hash_checks=hashes,rejected_run_witnesses=witnesses,independent_suffix_checks=suffix,missing=0,clock=clock('stage2_main_after')))

def attribution():
 clock('stage3_before');records=[];counts=collections.Counter();checks=0
 with (G/'donor_attribution.jsonl').open('w') as f:
  for row in rows(G/'census_sources.jsonl'):
   q=row['source'];j=row['job'];assert rebuild(q);assert q['source_hash']==j['expected_hash'] and not violations(q['pt'])
   r={k:q[k] for k in ['law','trial','book','language','source_hash']};r.update(slot=j['slot'],ordinal=j['ordinal'],attribution=[attribute(q,s) for s in [0,3]])
   for a in r['attribution']:
    assert a['forced']['largest']<=5
    # Exhaustive union check every actual class; independent diagonal runs are
    # checked for all sources in validation, including every above-five class.
    from independent796 import components
    c=components(L,a['full']['windows']);assert sorted(v['positions'] for v in a['classes'])==c['classes'];checks+=1
   records.append(r);f.write(canon(r)+'\n');counts[q['law']]+=1
   if len(records)%512==0:clock('stage3_progress',sources=len(records))
 assert counts==collections.Counter({law:2048 for law in SELECTED})
 summary=donor_aggregate(records);save('DONOR_SUMMARY.json',summary)
 text=render('DONOR',summary);(D/'DONOR_TABLE.md').write_text(text);validate_render('DONOR',text,summary)
 save('STAGE3.json',dict(complete=True,sources=len(records),full_union_checks=checks,counts=counts,clock=clock('stage3_after')))

if __name__=='__main__':
 mode=sys.argv[1]
 if mode in ['pilot','main']:prepare_jobs(mode)
 elif mode=='census_jobs':census_jobs()
 elif mode=='analyze':main_analysis()
 elif mode=='attribute':attribution()
 else:raise ValueError(mode)
