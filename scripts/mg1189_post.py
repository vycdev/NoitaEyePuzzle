"""Pushed freezes, one authorized Eye decode and exact first-death comparison."""
from mg1189_run import *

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

def freeze():
 clock('FREEZE1189_before')
 oldfreeze=read(OLD/'FREEZE1186.json')
 assert pin(G/'mg1189_solver')['sha256']==oldfreeze['binary']['sha256']
 for name in ('cd1186_solver.cpp','cd1186_afhost.cpp'):
  p=ROOT/'scripts'/name;x=next(x for x in oldfreeze['code']if x['path']==str(p.relative_to(ROOT)));assert pin(p)==x
 controls=[]
 for x in read(OLD/'FIRST_DEATH_INPUT_SEAL1186.json')['controls']:
  data=random_packet(x['seed'],x['label'].startswith('opening'))
  # Reproduce the exact original bytes, without opening any Eye packet.
  p=G/f"inputs/comparison_{x['label']}.json";write(p,dict(ct=data))
  assert pin(p)['sha256']==x['input']['sha256']
  controls.append(dict(label=x['label'],seed=x['seed'],input=pin(p)))
 m=child(['scripts/mg1189_readability.py'],120,'readability_prepare');assert m['reason']=='EXIT'
 power=read(R/'POWERED1189.json')['status']=='PASS'
 gatepass=(R/'OWNER_GATE1189.json').exists()and read(R/'OWNER_GATE1189.json')['status']=='PASS'
 if not gatepass:write(R/'EYE_NOT_RUN1189.json',dict(status='NOT_RUN',scope='No M1-3 ciphertext-only recovery decode',reason='R ladder/gate did not pass',legality_only_leftover_authorized=True))
 f=dict(stage='FREEZE1189',before_any_Eye_byte=True,packet_path=read(OLD/'FREEZE1186.json')['packet_path'],packet_sha=SHA,engine=pin(G/'mg1189_solver'),config=config(3),paid_bits=read(R/'DECODER_FREEZE1189.json')['paid_bits'],power_passed=power,gate_passed=gatepass,decoder_freeze=pin(R/'DECODER_FREEZE1189.json'),code=[pin(p)for p in sorted((ROOT/'scripts').glob('mg1189_*'))],controls=controls,first_death=dict(mode='DIRECT',initial_cap=240,initial_control='iid0',normal_controls=['iid0','iid1','iid2','opening0','opening1','opening2'],fallback='If first iid0 control lacks an exact boundary at240s, rerun iid0 plus opening0 plus Eye at equal600s. The240s probe is separate.',rank='Rank interval uses only equal-cap primary comparison controls. Any unresolved boundary makes SURVIVAL verdict UNKNOWN, as in1186; no censored value is promoted to a rank.',survival_rule='SURVIVAL_EXCESS if exact Eye death exceeds every completed equal-cap control; NO_EXCESS if all exact and at least one control survives as far; UNKNOWN if any boundary unresolved. Finite comparison only, not significance or family exclusion.'),Eye_decode='Only if gate passed: one full-first fd1 call600s, exact reencryption and A27v3 plus one per-body equal-count unigram-shuffle decoy. UNSAT uses remaining same cap for boundary.',readability=pin(R/'READABILITY1189.json'),readability_rule=RULE,scaling='Remaining6frozencontrols under same chosen first-death cap, then exposed R r4 and r5 pilots600s, then further menu entries. No longjob files read.',prior_information='All9 public geometry/mask/copies and1186 profile already exposed. M1-3 chosen for synthetic decodability; no held-out message or independent Eye signal claim.')
 inherited=['scripts/cd1186_solver.cpp','scripts/cd1186_solver_fullfirst.cpp','scripts/cd1186_afhost.cpp','scripts/sd1151_common.py','scripts/m101_1175_models.py','scripts/m101_1175_decoder.py','scripts/m97_1149_models.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/letterphase_1180_20261107/DECODER_FREEZE1180.json','results/coldecay_1186_20261108/ALIAS_REAL1186.json']
 f['inherited_pins']=[pin(ROOT/p)for p in inherited]
 write(R/'FREEZE1189.json',f);checkpoint('FREEZE1189 before any Eye bytes')
 return f

def packet():
 p=G/'inputs/eye_once.json'
 if p.exists():return read(p).get('ct',read(p).get('ciphertext'))
 f=read(R/'FREEZE1189.json')
 assert pin(G/'mg1189_solver')==f['engine']
 for x in f['code']:assert pin(ROOT/x['path'])==x,('FROZEN_CODE_DRIFT',x['path'])
 for x in f['inherited_pins']:assert pin(ROOT/x['path'])==x,('INHERITED_CODE_DRIFT',x['path'])
 assert not(R/'WALL1189.json').exists()or(R/'FREEZE1189M.json').exists()
 head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 subprocess.run(['git','fetch','origin','main'],check=True)
 assert subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main']).returncode==0
 raw=(ROOT/f['packet_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 p.write_bytes(raw);z=read(p);ct=z.get('ct',z.get('ciphertext'));assert list(map(len,ct))==L
 write(R/'EYE_ACCESS1189.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=head,cache=pin(p),one_cached_import=True,metadata_only_until_pushed_FREEZE1189=True))
 return ct

def review_sat(o,ct,cfg,tag,seed):
 check(o,cfg,ct)
 from mg1189_readability import score
 s=score(o['plaintext']);rng=random.Random(seed);decoy=[row.copy()for row in o['plaintext']]
 for row in decoy:rng.shuffle(row)
 d=score(decoy);x=dict(actual=s,equal_count_per_body_unigram_decoy=d,seed=seed,exact_reencryption=True,output=o.get('output'))
 write(R/f'READABILITY_{tag}1189.json',x)
 if tag.startswith('Eye'):
  text=[''.join(ABC[v]for v in row)for row in o['plaintext']]
  write(G/f'outputs/{tag}.text_review.json',dict(plaintext=text,review=x))
  print('SEALED_EYE_SAT_TEXT_REVIEW',json.dumps(dict(tag=tag,plaintext=text,review=x)),flush=True)
 if s['accepted_v3'] and tag.startswith('Eye'):
  write(R/'ALERT1189.json',dict(status='READABLE_EYE_SAT_STOP_FOR_VERIFICATION',review=x))
  raise RuntimeError('READABLE_EYE_SAT_STOP_FOR_VERIFICATION')
 return x

def interval(o):
 n=sum(L);d=o.get('first_death_cell')
 if o['status']=='SAT':return [n+1,n+1]
 if d is not None:return [d,d]
 return [o.get('solved_horizon',0)+1,n if o['status']=='UNSAT'else n+1]

def death_call(label,ct,cap,tag):
 o=call(dict(config=config(3),ct=ct,first_death=True,first_death_mode='DIRECT'),cap,tag)
 check(o,config(3),ct)
 if o['status']=='SAT':review_sat(o,ct,config(3),'Eye_death'if label=='Eye'else label,1189601000+len(tag))
 return dict(label=label,cap=cap,interval=interval(o),**{k:o.get(k)for k in('status','first_death_cell','solved_horizon','seconds','output')})

def summarize_death(rows,probe,cap):
 eye=next(x for x in rows if x['label']=='Eye');cs=[x for x in rows if x['label']!='Eye']
 lo,hi=eye['interval'];less_min=sum(x['interval'][1]<lo for x in cs);less_max=sum(x['interval'][0]<hi for x in cs)
 exact=all(x['interval'][0]==x['interval'][1]for x in rows)
 rank=dict(controls=len(cs),less_interval=[less_min,less_max],Eye_ascending_rank_interval=[1+less_min,1+less_max],exact=exact)
 if exact:rank.update(less=less_min,equal=sum(x['interval'][0]==lo for x in cs),greater=sum(x['interval'][0]>lo for x in cs))
 verdict=('SURVIVAL_EXCESS'if all(lo>x['interval'][0]for x in cs)else'NO_EXCESS')if exact and cs else'UNKNOWN'
 write(R/'FIRST_DEATH1189.json',dict(rows=rows,separate_240s_probe=probe,equal_cap=cap,rank=rank,verdict=verdict,one_based_body_major=True,censored_intervals=True,unknown_is_not_exclusion=True))

def main():
 clock('stage3_before')
 f=read(R/'FREEZE1189.json');ct=packet()
 if f['gate_passed']:
  o=call(dict(config=config(3),ct=ct,first_death=True),600,'Eye_R')
  check(o,config(3),ct);x=dict(status=o['status'],interval=interval(o),output=o.get('output'),seconds=o.get('seconds'),one_full_first_call=True)
  if o['status']=='SAT':x['review']=review_sat(o,ct,config(3),'Eye_R',1189600001)
  write(R/'EYE_DECODE1189.json',x);checkpoint('stage3 one gated Eye R decode')
 controls={x['label']:read(ROOT/x['input']['path'])['ct']for x in f['controls']}
 probe=death_call('iid0',controls['iid0'],240,'death_probe_iid0')
 exact=probe['interval'][0]==probe['interval'][1]
 cap=240 if exact else 600;labels=f['first_death']['normal_controls']if exact else['iid0','opening0'];rows=[]
 for label in labels+['Eye']:
  clock('first_death_call_before',label=label,cap=cap)
  row=probe if label=='iid0'and cap==240 else death_call(label,ct if label=='Eye'else controls[label],cap,'death_'+label)
  rows.append(row)
  if label=='Eye':summarize_death(rows,probe,cap)
 write(G/'outputs/death_state.json',dict(rows=rows,probe=probe,cap=cap))
 clock('stage3_first_death_complete');checkpoint('stage3 exact first-death equal-cap comparison')

if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='run':main()
 else:raise ValueError(sys.argv[1])
