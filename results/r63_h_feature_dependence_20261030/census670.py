from base670 import *
import features670 as F,audit670 as A,ranks670 as R,consumer670 as Q,bootstrap670 as B
import numpy as np,subprocess
RAW=('lag_counts','opportunities','first_counts','risk_counts','S2')
GF=('passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint','group_corner')

def extract(out,pilot=False):
 selected=set(load(D/'SELECTION.json')['pilot_and_literal_blocks']);t=time.monotonic();n=0;own=[];sample=[];block=None;source=None;parents={};counts=collections.Counter();language=collections.Counter();books=collections.Counter();pairings=0;physical=0;feature_seconds=0.;literal_seconds=0.
 with out.open('w') as f:
  for p in rows(SRC/'generated/main/packets.jsonl'):
   if pilot and p['trial'] not in selected:continue
   if p['trial']!=block:block=p['trial'];source=None;parents={}
   if not p['control']:
    if source is None:source=(p['source_hash'],p['pt'])
    else:assert source==(p['source_hash'],p['pt']);pairings+=1
    parents[p['id']]=p
   else:
    assert p['source_hash']==parents[p['parent_id']]['source_hash']
   ft=time.monotonic();r=F.recount(p);r['H_ORDER']=list(H);f.write(canonical(r)+'\n');own.append(r)
   # Own serialized row is saved before second route or archive comparison.
   independent=A.features(p);compare(r,independent,(*H,*RAW));feature_seconds+=time.monotonic()-ft;counts[p['id']]+=1;language[p['id'],p['language']]+=1;books[p['id'],bookid(p)]+=1;n+=1
   if p['trial'] in selected and pilot:
    lt=time.monotonic();h=A.literal(p['S']);assert h==p['H'];g=A.floors(p['S'],h);compare(r,g,tuple(g));independent2=A.features(dict(p,H=h));compare(r,independent2,(*H,*RAW))
    if p['control']:A.nullcheck(p,parents[p['parent_id']])
    else:physical+=A.physical(p)
    sample.append(dict(trial=p['trial'],arm=p['id'],language=p['language'],book=bookid(p),passages=len(h),literal_discovery='PASS',independent_graph_floors_H='PASS',physical_or_null='PASS'));literal_seconds+=time.monotonic()-lt
   if n%1024==0:print(json.dumps(dict(extract=n,seconds=time.monotonic()-t)),flush=True)
 # Only now reveal archived measurements. Exact identity alignment, tolerant real expressions.
 archived={ident(r):r for r in rows(SRC/'generated/main/rows.jsonl')};assert len(archived)==16384
 for r in own:
  old=archived[ident(r)];assert r['language']==old['language'] and r['book']==old['book'];compare(r,old,(*H,*RAW,*GF))
 if not pilot:
  assert n==16384 and counts==dict(R_6_3=4096,R_6_3_NULL=4096,K0=4096,LF4_TC6=1024,QT_TC6_3=1024,R_4_3=1024,R_8_0=1024)
  assert all(language[a,'en']==language[a,'fi']==counts[a]//2 for a in ARMS)
 if not pilot:
  prior=load(D/'PILOT_RECOUNT.json');sample=prior['literal_audits'];physical=prior['physical_characters']
  ownby={ident(r):r for r in own}
  for r in rows(G/'pilot_rows.jsonl'):assert canonical(ownby[ident(r)])==canonical(r)
 save('PILOT_RECOUNT.json' if pilot else 'CENSUS_RECOUNT.json',dict(status='PASS',packets=n,feature_routes=2,feature_seconds=feature_seconds,literal_seconds=literal_seconds,literal_audits_reused_from_pilot=not pilot,all_H_and_raw_arrays_recounted=n,archived_comparisons=n,own_rows_saved_before_comparison=True,counts=dict(counts),language_counts={a:{l:language[a,l] for l in ('en','fi')} for a in ARMS},book_counts={a:{b:v for (aa,b),v in books.items() if aa==a} for a in ARMS},source_pairings=pairings,literal_blocks=16,literal_carriers=len(sample),literal_audits=sample,physical_characters=physical,seconds=time.monotonic()-t,rows=pin(out)))
 return own

def discovery(src,dst):
 env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(G/'public'),EDIT_NAMESPACE='644000000')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'discover670.cjs'),str(src),str(dst)],check=True,env=env)
 return list(rows(dst))

def seeds():
 clock('seed_replay_before');t=time.monotonic();chosen=set(load(D/'SELECTION.json')['seed_blocks']);jobs=[q for q in load(SRC/'generated/main/jobs.json') if q['trial'] in chosen];where=G/'seed_replay';where.mkdir(exist_ok=False);save('jobs.json',jobs,where)
 env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(G/'public'),EDIT_NAMESPACE='644000000');subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'factory670.cjs'),str(where/'jobs.json'),str(where/'packets.jsonl'),str(START.timestamp()+P['cap_seconds']-P['reserve_seconds'])],check=True,env=env,cwd=ROOT)
 expected=[p for p in rows(SRC/'generated/main/packets.jsonl') if p['trial'] in chosen];actual=list(rows(where/'packets.jsonl'));assert len(actual)==56 and actual==expected
 own={ident(r):r for r in rows(G/'pilot_rows.jsonl')};n=0
 for p in actual:
  r=F.recount(p);r['H_ORDER']=list(H)
  assert ident(r) in own;assert canonical(r)==canonical(own[ident(r)])
  compare(r,A.features(p),(*H,*RAW));n+=1
 # The comparison includes full packet objects, not merely hashes or saved row replay.
 save('SEED_REPLAY.json',dict(status='PASS',blocks=sorted(chosen),packets=n,full_packets_equal=True,empty_owned_storage=True,own_rows_second_route=True,seconds=time.monotonic()-t,generated=pin(where/'packets.jsonl')));clock('seed_replay_checkpoint')

def pilot():
 clock('pilot_before');checkfreeze();assert all(load(D/n)['status']=='PASS' for n in ('CONTROLS.json','SENSITIVITY.json','SERIALIZED_MUTANTS.json'));t=time.monotonic();rs=extract(G/'pilot_rows.jsonl',True);selected=set(load(D/'SELECTION.json')['pilot_and_literal_blocks']);pfile=G/'pilot_packets.jsonl'
 with pfile.open('w') as f:
  for p in rows(SRC/'generated/main/packets.jsonl'):
   if p['trial'] in selected:f.write(canonical(p)+'\n')
 td=time.monotonic();hh=discovery(pfile,G/'pilot_discovery.jsonl');discovery_seconds=time.monotonic()-td;expected={(p['trial'],p['id']):p['H'] for p in rows(pfile)}
 for q in hh:assert q['H']==expected[q['trial'],q['id']]
 seeds();z=R.export(rs,G/'pilot_report');w,des=B.weights(rs,P['bootstrap']['seed'],2000);np.save(G/'pilot_weights.npy',w);arr,info=B.calculate(rs,w,G/'pilot_bootstrap');B.export_summary(arr,info,G/'pilot_report');other,oi=B.calculate(rs,w,G/'pilot_reconstruction',independent=True,reference=arr)
 for s,a,tg,v,X,plan,ix in B.setup(rs):Q.check_result(X,plan.calc())
 elapsed=time.monotonic()-t;used=clock('pilot_checkpoint');sens=load(D/'SENSITIVITY.json');recount=load(D/'PILOT_RECOUNT.json');plans=B.setup(rs)
 # Main per-arm sizes divided by pilot arm sizes: conservative maximum32x for all runtime.
 # Bootstrap timing is dominated by rows and fixed overhead; full-shaped instrument is direct benchmark.
 full_bs=max(r['elapsed'] for r in sens['instruments']);full_census=recount['feature_seconds']*(16384/len(rs))+60;forecast=full_census+full_bs+60
 release=sens['status']=='PASS' and used+2*forecast+P['reserve_seconds']<=P['target_seconds'] and used+2*forecast+P['reserve_seconds']<P['cap_seconds']
 save('RELEASE.json',dict(status='PASS' if release else 'RUNTIME_STOP',pilot_carriers=len(rs),pilot_blocks=16,pilot_remains_in_census=True,pilot_seconds=elapsed,full_remaining_forecast=forecast,full_recount_forecast=full_census,actual_full_size_2000draw_bootstrap_and_independent_seconds=full_bs,report_overhead_allowance_seconds=60,additional_census_IO_allowance_seconds=60,reserve_delivery_seconds=P['reserve_seconds'],twice_remaining_plus_reserve=2*forecast+P['reserve_seconds'],used_seconds=used,target_seconds=P['target_seconds'],cap_seconds=P['cap_seconds'],release=release))
 if not release:raise TimeoutError('pilot forecast does not fit90min release')

def main():
 clock('census_before');checkfreeze();assert load(D/'RELEASE.json')['release'];assert sha(SRC/'generated/main/packets.jsonl')==load(D/'AUTHENTICATION.json')['main'][1]['sha256'];t=time.monotonic();rs=extract(G/'rows670.jsonl');clock('census_recount_checkpoint')
 hh=list(rows(G/'pilot_discovery.jsonl'));assert len(hh)==112
 save('DISCOVERY.json',dict(status='PASS',canonical_detector_shared=True,carriers=112,independent_literal_carriers=112,completed_pilot_audit_reused=True,all16384_H_coordinates_and_raw_arrays_recounted=True));clock('discovery_checkpoint')
 z=R.export(rs);assert Q.verified_artifacts(rs,D)==42;checks=[]
 for s,a,tg,v,X,plan,ix in B.setup(rs):Q.check_result(X,plan.calc());checks.append(dict(scope=s,arm=a,subset=tg,n=len(v)))
 save('MATRIX_RECONSTRUCTION.json',dict(status='PASS',cohorts=checks,independent='expanded observations, scipy average ranks, norm Gram and SVD',pairwise_N_and_statuses=True));clock('matrices_checkpoint')
 clock('bootstrap_before');w,design=B.weights(rs,P['bootstrap']['seed'],2000);np.save(G/'weights.npy',w);save('BOOTSTRAP_DESIGN.json',design);arr,info=B.calculate(rs,w,G/'bootstrap');B.export_summary(arr,info,D);clock('bootstrap_checkpoint')
 clock('bootstrap_independent_before');other,oi=B.calculate(rs,w,G/'bootstrap_independent',independent=True,reference=arr);save('BOOTSTRAP_RECONSTRUCTION.json',dict(status='PASS',draws=2000,all42cohorts=True,all_pairwise_N_rho_spectra_statuses_masses=True,seconds=oi['seconds'],numerical_tolerance=dict(absolute=4e-10,relative=2e-8)));clock('bootstrap_independent_checkpoint')
 # Canonical replay of all production consumers, independently validated above.
 clock('canonical_replay_before');again=dict(np.load(G/'bootstrap/draws.npz'));w2,_=B.weights(rs,P['bootstrap']['seed'],2000);assert np.array_equal(w,w2);B.export_summary(again,info,G/'empty_rebuild');R.export(list(rows(G/'rows670.jsonl')),G/'empty_rebuild')
 names=['MATRICES_'+s.upper()+'.json' for s in SCOPES]+['BOOTSTRAP_'+s.upper()+'.json' for s in SCOPES]+['MATRICES.md'];replays=[]
 for n in names:assert (D/n).read_bytes()==(G/'empty_rebuild'/n).read_bytes();replays.append(n)
 save('VALIDATION.json',dict(status='PASS',all_carriers_second_H_raw_recount=16384,literal_balanced_blocks=16,literal_carriers=112,nine_books=True,complete7arm_blocks=16,seed_blocks=8,seed_packets=56,independent_primary_cohorts=42,bootstrap_draws=2000,bootstrap_independent_draws=2000,canonical_saved_draw_report_replay=2000,bootstrap_weights_seed_replayed=True,production_draw_rerun=False,JSON_Markdown_replay=replays,seconds=time.monotonic()-t));clock('validation_checkpoint')
if __name__=='__main__':{'pilot':pilot,'main':main}[__import__('sys').argv[1]]()
