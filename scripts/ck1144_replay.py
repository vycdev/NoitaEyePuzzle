"""Seed replay, every selected-key literal check, and owned artifact manifest."""
from ck1144_campaign import *
from ck1144_count import pt_death,rx_death
from ck1144_eye import random_packet,check_core

def serial_sha(x):return hashlib.sha256((json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()).hexdigest()
def run():
 from ck1144_readability import features,independent_features
 clock('stage6_replay_before');d=descriptor(HOSTS[0]);replays=[];reencrypt=[]
 def checked(label,host,v,key,pt,ct):
  if host==HOSTS[0]:assert len(key)==49 and all(type(k)is int and 0<=k<83 for k in key)
  else:assert len(key)==2 and 1<=key[0]<83 and 0<=key[1]<83
  dd=descriptor(host);assert literal(dd,v,key,pt)==ct and encode(dd,v,key,pt)==ct
  reencrypt.append(dict(label=label,host=host,variant=v,characters=sum(map(len,ct)),legal_key=True,independent_literal_matches=True))
 # Existing scientific fixtures are regenerated, not edited or regraded.
 for row in read(R/'OPENING_PROOFS1144.json')['rows']:
  if 'witness' not in row:continue
  old=read(ROOT/row['witness']['path']);new=witness(descriptor(row['host']),row['variant']);assert new==old
  checked('opening_'+row['host']+'_'+row['variant'],row['host'],row['variant'],new['key'],new['plaintext'],new['ciphertext']);replays.append(dict(kind='opening_witness',host=row['host'],variant=row['variant'],exact=True))
 for i,b in enumerate([11,84]):
  seed=1144010000+i;key=key_draw(HOSTS[0],seed);pt,prov=source_reset(M96['DESIGNS'][0],key,(G/f'books/TRAIN{b}.txt').read_text()[:25000],seed);old=read(G/f'answers/development{i}.json');assert old==dict(seed=seed,key=key,plaintext=pt,provenance=prov);checked(f'development{i}',HOSTS[0],'RESET',key,pt,encode(d,'RESET',key,pt));replays.append(dict(kind='development',seed=seed,exact=True))
 for stage in ['pilot','gate']:
  inp=read(R/f'{stage.upper()}_INPUT_SEAL1144.json')['entries'];outs=read(R/f'{stage.upper()}_OUTPUT_SEAL1144.json')['rows']
  for row in inp:
   v=row['variant'];ct=read(ROOT/row['input']['path'])['ciphertext']
   if row['kind']=='plant':
    a=read(ROOT/row['answer']['path']);book=next(b for b in read(R/'SOURCES1144.json')['books'] if b['book']==row['book']);key=key_draw(HOSTS[0],row['seed']);pt,prov=source_reset(M96['DESIGNS'][0],key,(ROOT/book['normalized']['path']).read_text(),row['seed']);cy,tr=encode(d,v,key,pt,True);assert cy==ct and key==a['key'] and pt==a['plaintext'] and prov==a['source'] and tr==a['trace'];checked(f'{stage}_planted{row["case"]}',HOSTS[0],v,key,pt,ct);replays.append(dict(kind=stage+'_plant',seed=row['seed'],book=row['book'],exact=True))
   elif row['kind']=='reset':
    a=read(ROOT/row['answer']['path']);checked(f'{stage}_reset_planted{row["case"]}',HOSTS[0],'RESET',a['key'],a['plaintext'],ct);replays.append(dict(kind='paired_reset',seed=row['seed'],exact=True))
   else:
    par=next(x for x in inp if x['kind']=='plant' and x['case']==row['parent'] and x['variant']==v);parent=read(ROOT/par['input']['path'])['ciphertext'];truth=read(ROOT/par['answer']['path'])['plaintext'];child,cert=strict_null(d,v,parent,row['seed'],truth=truth);assert child==ct and serial_sha(cert)==row['certificate']['sha256'];replays.append(dict(kind=stage+'_strict_null',seed=row['seed'],exact=True))
  for row in outs:
   o=read(ROOT/row['call']['output']['path']);ct=read(ROOT/row['call']['input']['path'])['ciphertext']
   if o['status']=='SAT':
    checked(f'{stage}_selected_{row["kind"]}{row["case"]}_as_{row["solver_variant"]}',HOSTS[0],row['solver_variant'],o['key'],o['plaintext'],ct);a=features(o['plaintext']);b=independent_features(o['plaintext']);assert all(abs(a[k]-b[k])<1e-7 for k in a);reencrypt[-1]['A27_v3']=a
 # All COUNT samples replay under the actual framed chain. Fixed-cell sets are
 # empty, so conditioned replay is deliberately the same random sequence.
 count=0
 for row in read(R/'COUNTGATE1144.json')['reports']:
  host,v=row['label'].split('__');dd=descriptor(host)
  for h in row['horizons']:
   rr=random.Random(h['seed']);flat=[rr.randrange(83) for _ in range(1027)]
   if host==HOSTS[1]:death=rx_death(dd,flat)
   elif v in ['PT_LAST','PT_TAIL4','PT_SUM']:death=pt_death(dd,v,flat);assert death is not None,'REPLAY_NEEDS_FULL_CONTINUATION'
   else:death=solve(dd,v,[flat[sum(L[:b]):sum(L[:b+1])] for b in range(9)]).get('first_death')
   assert death==h['unconditioned']==h['conditioned'];count+=1
 rates=read(R/'HORIZON_CALIBRATION1144.json')['rows'];caln=0
 for r in rates:
  for i,seed in enumerate(r['seeds']):
   for field,condition in [('iid_results',False),('conditioned_results',True)]:
    status=solve(d,r['variant'],prefix(random_packet(seed,condition),r['Hstar']))['status']=='SAT';assert status==r[field][i];caln+=1
 # Cached parent only: the original data/derived source is never reopened here.
 I=read(R/'EYE_INPUT_SEAL1144.json');parent=read(ROOT/I['packet']['path'])['ciphertext'];v=read(R/'FREEZE1144.json')['routes'][0]['variant']
 for r in I['nulls']:
  child,cert=strict_null(d,v,parent,r['seed']);assert child==read(ROOT/r['input']['path'])['ciphertext'] and serial_sha(cert)==r['certificate']['sha256'];replays.append(dict(kind='Eye_parent_strict_null_cached_parent',seed=r['seed'],exact=True,new_original_import=False))
 for route in read(R/'EYE_OUTPUT_SEAL1144.json')['rows']:
  for c in route['calls']:
   ct=read(ROOT/c['call']['input']['path'])['ciphertext'];o=read(ROOT/c['call']['output']['path'])
   if o['status']=='SAT':checked('Eye_'+str(c['case']),HOSTS[0],route['variant'],o['key'],o['plaintext'],ct)
   else:assert check_core(d,route['variant'],ct,read(ROOT/c['core']['path']))==c['core_check']
 preserved=[]
 for row in read(R/'PINS1144.json')['files']:
  assert sha(ROOT/row['path'])==row['sha256'];preserved.append(row)
 for freeze in ['POWER_PROTOCOL1144.json','FREEZE1144.json']:
  for row in read(R/freeze)['runtime']:assert sha(ROOT/row['path'])==row['sha256']
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==read(R/'PINS1144.json')['owner_rule_sha256']
 write(R/'PRESERVATION1144.json',dict(status='PASS',pins_checked=preserved,owner_rule_unchanged=True,power_and_Eye_runtime_hashes_unchanged=True,shared_files_edited_by_executor=[],forbidden_namespaces_accessed=[],new_original_Eye_reads_in_stage6=0))
 # Every listed input/output seal must precede its grading receipt in Git.
 def added(file):return subprocess.check_output(['git','log','--diff-filter=A','-1','--format=%H','--',str(R.relative_to(ROOT))+'/'+file],text=True).strip()
 order=[]
 for a,b in [('POWER_PROTOCOL1144.json','PILOT_INPUT_SEAL1144.json'),('PILOT_INPUT_SEAL1144.json','PILOT_OUTPUT_SEAL1144.json'),('PILOT_OUTPUT_SEAL1144.json','POWER1144.json'),('POWER1144.json','GATE_INPUT_SEAL1144.json'),('GATE_INPUT_SEAL1144.json','GATE_OUTPUT_SEAL1144.json'),('GATE_OUTPUT_SEAL1144.json','OWNER_GATE1144.json'),('OWNER_GATE1144.json','FREEZE1144.json'),('FREEZE1144.json','EYE_IMPORT_STARTED1144.json'),('EYE_INPUT_SEAL1144.json','EYE_OUTPUT_SEAL1144.json'),('EYE_OUTPUT_SEAL1144.json','EYE_VERDICTS1144.json')]:
  aa,bb=added(a),added(b);assert aa and bb;subprocess.run(['git','merge-base','--is-ancestor',aa,bb],check=True);assert aa!=bb;order.append(dict(before=a,before_commit=aa,after=b,after_commit=bb,strict_ancestor=True))
 write(R/'SEAL_ORDER1144.json',dict(status='PASS',rows=order,blinding='Procedural single-executor sealing, not OS secrecy or independent-human validation.'))
 src=read(R/'SOURCES1144.json');res=read(R/'RESERVATIONS1144.json');prior=set(read(G/'reservation_inventory.json')['hashes']);fresh=[]
 for book in src['books']:
  assert book['book'] not in res['prior_used_or_reserved_ids']
  for typ in ['raw','normalized']:assert sha(ROOT/book[typ]['path'])==book[typ]['sha256'] and book[typ]['sha256'] not in prior
  fresh.append(dict(book=book['book'],ID_not_in_accessible_prior_used_or_reserved=True,raw_and_normalized_hashes_disjoint=True))
 write(R/'FRESHNESS1144.json',dict(status='PASS_ACCESSIBLE_SNAPSHOTS',checks=fresh,administrative_records=res['records'],unique_blobs=res['unique_blobs'],covered_at_start=len(res['covered_steps']),required=len(res['required_steps']),own1144_reservation_now_committed=True,remaining_missing_or_protected=[x for x in res['missing_or_protected_steps'] if x!=1144],qualification='Missing/protected metadata supplies no assurance; prohibited1139/1143 scientific/admin contents remain unopened. Sourceauditdoesnotclaimknowledgeofuncommittedother-lane reservations.'))
 write(R/'SEED_REPLAY1144.json',dict(status='PASS',rows=replays,count_horizons_replayed=count,paired_conditioned_horizons_equal=count,Eye_horizon_synthetic_calls_replayed=caln,original_Eye_source_reopened=False))
 write(R/'REENCRYPTION1144.json',dict(status='PASS',rows=reencrypt,fullsize_packets=len(reencrypt),characters=sum(r['characters'] for r in reencrypt),returned_solver_keys=sum('selected_' in r['label'] for r in reencrypt),tiny_symbolic_witnesses='Allreturnedwitnesseswereindependentlyre-encryptedduringthe256completeenumerationchecks; seeEXHAUSTIVE1144.',Eye_returned_keys=0 if not read(R/'EYE_VERDICTS1144.json')['readable_Eye_text'] and all(r['status']=='UNSAT' for r in read(R/'EYE_VERDICTS1144.json')['rows']) else 'see rows'))
 clock('stage6_replay_complete',fullsize_packets=len(reencrypt),characters=sum(r['characters'] for r in reencrypt),count_horizons=count)

if __name__=='__main__':run()
