"""Frozen post-freeze packet/profile/first-death evaluation. No import reads Eye."""
from cd1186_harness import *
from cd1186_model import *
from cd1186_profile import statistic,features,FAMILIES
import numpy as np

def random_packet(seed,conditioned=False):
 rng=random.Random(seed)
 if not conditioned:return [[rng.randrange(83)for _ in range(n)]for n in L]
 cc,neq=union_geometry(copies=[]);neighbors=collections.defaultdict(set)
 for x,y in neq:neighbors[x].add(y);neighbors[y].add(x)
 vals={}
 for row in cc:
  for root in row:
   if root not in vals:
    banned={vals[n]for n in neighbors[root]if n in vals};vals[root]=rng.choice([x for x in range(83)if x not in banned])
 return [[vals[x]for x in row]for row in cc]

def evaluate_profile(ct):
 x=statistic(ct);assert x['K']==50 and x['n']==1471;card=read(R/'PROFILE_BANDS1186.json');v=features(x);comparison={};pairs=read(R/'PAIR_BANDS1186.json')['bands']
 for f in FAMILIES:
  comparison[f]={}
  for lang,bs in card['bands'][f].items():
   comparison[f][lang]=dict(K_band=[bs[0]['q005'],bs[0]['q995']],bins_bands=[[b['q005'],b['q995']]for b in bs[1:7]],side_bands=[[b['q005'],b['q995']]for b in bs[7:9]],subtree_bands=[[b['q005'],b['q995']]for b in bs[9:12]],features_outside=[card['feature_order'][j]for j,(z,b)in enumerate(zip(v,bs))if not b['q005']<=z<=b['q995']],K_contains=bs[0]['q005']<=x['K']<=bs[0]['q995'],pair_features_outside=[p for p,(k,n)in x['body_pair'].items()if not pairs[f][lang][p]['q005']<=k<=pairs[f][lang][p]['q995']])
 robust={}
 for arm,langs in card['robustness'].items():
  robust[arm]={lang:dict(K_band=[bs[0]['q005'],bs[0]['q995']],COLUMN_LOW=x['K']<bs[0]['q005'],features_outside=[card['feature_order'][j]for j,(z,b)in enumerate(zip(v,bs))if not b['q005']<=z<=b['q995']],bins_bands=[[b['q005'],b['q995']]for b in bs[1:7]],side_bands=[[b['q005'],b['q995']]for b in bs[7:9]])for lang,bs in langs.items()}
 candidates=[]
 for r in(2,3,6):
  f='M1-'+str(r);bs=list(card['bands'][f].values());lo=min(b[0]['q005']for b in bs);hi=max(b[0]['q995']for b in bs)
  if lo<=x['K']<=hi:
   vals=np.array(sum([read(G/f'outputs/profile_{f}_{lang}.json')['features']for lang in('EN','FI')],[]));mu=vals[:,1:7].mean(0);sd=vals[:,1:7].std(0).clip(1);distance=float((((np.array(x['bins_K'])-mu)/sd)**2).sum());candidates.append((distance,r))
 powered=read(R/'POWER1186.json')['powered'];rstar=min(candidates)[1]if candidates and powered else 3
 t0means=np.mean([[b['mean']for b in card['bands']['T0'][lg]]for lg in('EN','FI')],axis=0);deficits=(t0means-np.array(v)).tolist();pair_deficits={p:sum(pairs['T0'][lg][p]['mean']for lg in('EN','FI'))/2-k for p,(k,n)in x['body_pair'].items()}
 o=dict(statistic=x,T0_expected_features=t0means.tolist(),T0_deficits=deficits,T0_pair_deficits=pair_deficits,comparison=comparison,robustness=robust,rstar=rstar,r_candidates=[dict(distance=d,r=r)for d,r in sorted(candidates)],profile_power=powered,scope='Descriptive simultaneous marginal-band comparison; not a joint calibrated p-value or universal family exclusion.')
 write(R/'EYE_PROFILE1186.json',o);return o

def main():
 clock('stage3_before');f=read(R/'FREEZE1186.json');freeze_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert subprocess.check_output(['git','status','--porcelain','--',str(R/'FREEZE1186.json')],text=True).strip()==''
 for p in f['code']:assert pin(ROOT/p['path'])==p,('FREEZE_DRIFT',p['path'])
 assert pin(G/'cd1186_solver')==f['binary']
 for name in('profile','power','model','aliases','pilots','pair_bands','sources','readability','structure'):
  x=f[name];assert pin(ROOT/x['path'])==x,('FROZEN_RECEIPT_DRIFT',name)
 for x in f['inherited_pins']+f['source_files']+f['readability_files']+[z['input']for z in f['comparison_inputs']+f['diagnostic_inputs']]:assert pin(ROOT/x['path'])==x,('FROZEN_INPUT_DRIFT',x['path'])

 subprocess.run(['git','fetch','origin','main'],check=True)
 assert subprocess.run(['git','merge-base','--is-ancestor',freeze_head,'origin/main']).returncode==0
 # Only authorized cached1179packet, same as1183. Resolve exact path from
 # committed1183freeze metadata; never search raw or other output folders.
 cache=ROOT/f['packet_path'];raw=cache.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 local=G/'inputs/eye_cached.json';assert not local.exists();local.write_bytes(raw);z=read(local);ct=z.get('ct',z.get('ciphertext'));assert ct and list(map(len,ct))==L
 write(R/'EYE_ACCESS1186.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=freeze_head,cache=pin(local),one_cached_import=True,prior_exposure='K50,49perclockKcounts,all public tree/mask/copies; new pair/distance allocations unexamined.'))
 profile=evaluate_profile(ct);r=profile['rstar'];pilot=read(R/'PILOT1186.json');powered=pilot['powered'].get(str(r),False)
 write(R/'SELECTION1186.json',dict(rstar=r,paid_bits=read(R/'MODEL1186.json')['bits'][str(r)],selected_by_frozen_profile_rule=True,pilot_powered=powered))
 # A selected powered family requires its fresh ladder/gate before full Eye
 # recovery. Ungated calls below ask legality/first-death only.
 from cd1186_validation import selected_validation,diagnose_H
 H=diagnose_H(r)
 validation=selected_validation(r,powered);validation['H']=H
 write(R/'VALIDATION1186.json',validation)
 cap=f['first_death_cap'];mode='FULL_FIRST'if validation.get('gate')=='PASS'and validation.get('Lstar')=='R'else'DIRECT';rows=[];packets=[('iid'+str(i),random_packet(1186990000+i))for i in range(6)]+[('opening'+str(i),random_packet(1186991000+i,True))for i in range(6)]
 # Controls first, Eye last; all same frozen solver, cap and finite key family.
 descriptors=[]
 for i,(label,data)in enumerate(packets):
  path=G/f'inputs/comparison_packet_{label}.json';assert read(path)['ct']==data;assert pin(path)==next(z['input']for z in f['comparison_inputs']if z['label']==label);descriptors.append(dict(label=label,seed=1186990000+i if i<6 else 1186991000+i-6,input=pin(path)))
 write(R/'FIRST_DEATH_INPUT_SEAL1186.json',dict(controls=descriptors,Eye=pin(local),equal_caps=cap,order=[k for k,_ in packets]+['Eye'],no_language_search=True))
 for tag,data in packets+[('Eye',ct)]:
  if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+30>11400:
   rows.append(dict(label=tag,status='UNRUN_TIME_LIMIT'));continue
  o=call(dict(config=config(r),ct=data,first_death=True,first_death_mode=mode),cap,'death_'+tag);check(o,config(r),data);rows.append(dict(label=tag,**{k:o.get(k)for k in('status','first_death_cell','solved_horizon','seconds','global_settings','branches','output')}));write(R/'FIRST_DEATH1186.json',dict(rows=rows))
  if o['status']=='SAT':
   from cd1186_readability import score
   s=score(o['plaintext']);seed=1186992000+len(rows)-1;rg=random.Random(seed);decoy=[row.copy()for row in o['plaintext']]
   for row in decoy:rg.shuffle(row)
   ds=score(decoy);write(R/f'READABILITY_{tag}1186.json',dict(actual=s,equal_count_unigram_decoy=ds,decoy_seed=seed,one_decoy_per_returned_SAT=True,report_only=True))
   if tag=='Eye':write(R/'EYE_SAT_READABILITY1186.json',s)
   if tag=='Eye'and s['accepted_v3']:

    write(R/'ALERT1186.json',dict(status='READABLE_EYE_SAT_STOP_FOR_VERIFICATION',output=o['output'],score=s));break
 eye=next((x for x in rows if x['label']=='Eye'),{});ds=[x.get('first_death_cell')for x in rows if x['label']!='Eye'];d=eye.get('first_death_cell');rank=None if d is None or any(x is None for x in ds)or len(ds)!=12 else dict(less=sum(x<d for x in ds),equal=sum(x==d for x in ds),greater=sum(x>d for x in ds),total=12)
 write(R/'FIRST_DEATH1186.json',dict(rows=rows,rank=rank,rank_status='EXACT'if rank else'UNKNOWN_TIME_LIMIT',body_major=True,one_based=True,route='ONE_GATED_R_DECODE'if validation.get('gate')=='PASS'and validation.get('Lstar')=='R'else'UNGATED_LEGALITY_ONLY',unknown_is_not_exclusion=True))
 clock('stage3_complete',rstar=r,first_death_rank=rank);checkpoint('stage3 frozen Eye profiles and matched first death comparison')
if __name__=='__main__':main()
