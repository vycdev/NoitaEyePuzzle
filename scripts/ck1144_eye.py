"""Frozen earned full decode or exact horizon legality, single Eye import."""
from ck1144_campaign import *
from ck1144_solver import prefix,solve,dial_constraints

def random_packet(seed,conditioned=False):
 rng=random.Random(seed);ct=[[rng.randrange(83) for _ in range(l)] for l in L]
 if not conditioned:return ct
 for b in range(1,9):
  f=max(fork(i,b) for i in range(b));ref=next(i for i in range(b) if fork(i,b)==f);ct[b][:f]=ct[ref][:f];bad={ct[i][f] for i in range(b) if fork(i,b)==f};ct[b][f]=rng.choice([g for g in range(83) if g not in bad])
 for t,eq in enumerate(MASK):
  if eq:ct[1][t]=ct[0][t]
  elif ct[1][t]==ct[0][t]:ct[1][t]=rng.choice([g for g in range(83) if g!=ct[0][t]])
 assert tree_ok(ct)
 return ct

def freeze():
 clock('stage5_freeze_before');power=read(R/'POWER1144.json')['rows'];gates={r['variant']:r for r in read(R/'OWNER_GATE1144.json')['rows']};routes=[];cal=[];d=descriptor(HOSTS[0])
 for p in power:
  v=p['variant'];g=gates.get(v);earned=bool(g and g['verdict']=='GATE_PASS')
  if not earned and not p['exclusion_powered']:continue
  H=1027 if earned else p['Hstar'];assert H and H<=1027;routes.append(dict(host=HOSTS[0],variant=v,route='GATED_FULL_DECODE' if earned else 'EXACT_HORIZON_LEGALITY',Hstar=H,pilot=p['verdict'],owner_gate=g['verdict'] if g else 'NOT_AUTHORIZED',exclusion_power_predicate=p['exclusion_powered']))
  iid=[];rel=[]
  for i in range(64):
   seed=1144250000+i;iid.append(solve(d,v,prefix(random_packet(seed),H))['status']=='SAT');rel.append(solve(d,v,prefix(random_packet(seed,True),H))['status']=='SAT')
  cal.append(dict(variant=v,Hstar=H,seeds=list(range(1144250000,1144250064)),iid_survivors=sum(iid),iid_trials=64,conditioned_survivors=sum(rel),conditioned_trials=64,iid_results=iid,conditioned_results=rel,conditioning='Sequentialexact36forkand49maskconstructor. No no-double/histogram/copy conditioning and no uniform-conditional or p-value claim.'))
 write(R/'HORIZON_CALIBRATION1144.json',dict(status='FROZEN_SYNTHETIC_BEFORE_EYE',rows=cal,Eye_imports=0))
 write(R/'FREEZE1144.json',dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',routes=routes,framing='933/959: originalc1onward, placementIDs0..8 E1,W1,E2,W2,E3,W3,E4,W4,E5; originalc0droppedandunused.',source='data/derived/messages.json',source_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',packet_sha256=PACKET_SHA,power=pin(R/'POWER1144.json'),owner_gate=pin(R/'OWNER_GATE1144.json'),protocol=pin(R/'POWER_PROTOCOL1144.json'),opening_tree=pin(R/'OPENINGTREE1144.json'),horizon_calibration=pin(R/'HORIZON_CALIBRATION1144.json'),owner_rule_sha256=read(R/'PINS1144.json')['owner_rule_sha256'],Eye_null_seeds=list(range(1144300000,1144300004)),solver_cap_seconds=10,Eye_stage_cap_seconds=1200,source_law='No source/window constraints in legality or decode: all A27 sequences under the complete frozen mechanical model.',selection='Lexicographically smallestcomplete49dialkey, no language ranking or tuning.',prediction='Whether the entire frozen chained paid-keyspace admits the full1027Eyepacket, orHstarifexclusiononly. Historicalresetlegalityandallninepublishedstructureareknown; no new independent statistical evidence is claimed from matching a previously published prefix core.',claims='UNSATonlywith independently exhaustive83valuecorecheck, including explicitly observed carry dependencies. GatedSATsealedbeforeA27v3readout. Any cappedcallUNKNOWNandREQUEST_DRAFT_1144_READY, neverexclusion.',runtime=[pin(ROOT/'scripts'/n) for n in ['ck1144_models.py','ck1144_solver.py','ck1144_nulls.py','ck1144_eye.py','ck1144_readability.py','ck1144_common.py']],owned='Task-specificfilesonly; sharedledgerandmapsunchangedbythisexecutor.'))
 checkpoint('stage5 FREEZE1144 earned routes and random-string rates before Eye')

def import_once():
 clock('stage5_import_before');frozen(R/'FREEZE1144.json');assert not (R/'EYE_IMPORT_STARTED1144.json').exists(),'NO_SECOND_IMPORT'
 rel=str(R.relative_to(ROOT))+'/FREEZE1144.json';commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
 write(R/'EYE_IMPORT_STARTED1144.json',dict(freeze_commit=commit,utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_import_allowance=1))
 raw=(ROOT/'data/derived/messages.json').read_bytes() # Sole original Eye file read.
 assert hashlib.sha256(raw).hexdigest()==read(R/'FREEZE1144.json')['source_sha256'];data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:] for n in names]
 assert list(map(len,ct))==L and all(type(g)is int and 0<=g<83 for row in ct for g in row) and len(set(sum(ct,[])))==83 and not any(a==b for row in ct for a,b in zip(row,row[1:])) and tree_ok(ct)
 p=G/'inputs/EYE_INPUT1144.json';write(p,dict(ciphertext=ct));assert sha(p)==PACKET_SHA;prepare_null();nulls=[];d=descriptor(HOSTS[0]);v=read(R/'FREEZE1144.json')['routes'][0]['variant']
 for i in range(4):
  seed=1144300000+i;child,cert=strict_null(d,v,ct,seed);np_=G/f'inputs/EYE_NULL{i}_1144.json';cp=G/f'outputs/EYE_NULL{i}_CERT1144.json';write(np_,dict(ciphertext=child));write(cp,cert);nulls.append(dict(case=i,seed=seed,input=pin(np_),certificate=pin(cp)))
 write(R/'EYE_INPUT_SEAL1144.json',dict(original_imports=1,freeze_commit=commit,packet=pin(p),nulls=nulls,before_any_Eye_fit=True,indexing='Originalc1onward;originalc0unused.'))
 checkpoint('stage5 single Eye import and four strict parent-null seals')

def core(d,v,ct):
 by=collections.defaultdict(list)
 for p,D,a in dial_constraints(d,v,ct):by[p].append((D,a))
 def intersection(rows):
  s=set(range(83))
  for D,a in rows:s&=D
  return s
 for p,rows in by.items():
  if intersection(rows):continue
  keep=rows[:]
  for atom in rows:
   trial=[x for x in keep if x is not atom]
   if not intersection(trial):keep=trial
  atoms=[x[1] for x in keep];deps=[]
  for a in atoms:
   b,t=a['body'],a['clock']
   if v=='DELAY49_CT_LAST' and b and t>=49:deps.append(dict(body=b-1,clock=len(ct[b-1])-1,glyph=ct[b-1][-1]))
  cert=dict(status='CONDITIONAL_DELETION_MINIMAL_DOMAIN_CORE',phase=p,atoms=atoms,carry_dependencies=deps,scope='All observed carry-source glyphs are fixed premises from the completeinputprefix. Minimality is among per-phase emissionconstraints conditional on these premises, not claimed for the union of physical glyph cells.')
  check=check_core(d,v,ct,cert);return cert,check
 raise AssertionError('UNSAT_WITHOUT_EMPTY_PHASE')

def check_core(d,v,ct,c):
 assert v=='DELAY49_CT_LAST';B=list(M96['bank'](0));p=c['phase'];atoms=c['atoms'];survivors=[]
 def choices(atom,k):
  b,t,g=atom['body'],atom['clock'],atom['glyph'];assert ct[b][t]==g
  pp=t if t<49 else (t-[54,57,60,50,52,54,56,58,60][b])%49;assert pp==p
  off=ct[b-1][-1] if b and t>=49 else 0;wheel=list(range(83));wheel=wheel[k:]+wheel[:k];images=[wheel[x] for x in B]
  if t>=49:images=[M96['chart'](b)[x] for x in images]
  return [(a,(g0+off)%83) for a,g0 in enumerate(images)]
 for dep in c['carry_dependencies']:assert ct[dep['body']][dep['clock']]==dep['glyph']
 for k in range(83):
  if all(any(g==a['glyph'] for _,g in choices(a,k)) for a in atoms):survivors.append(k)
 assert not survivors
 deletes=[]
 for removed in atoms:
  rest=[x for x in atoms if x is not removed];valid=next((k for k in range(83) if all(any(g==a['glyph'] for _,g in choices(a,k)) for a in rest)),None);assert valid is not None;deletes.append(dict(deleted=dict(body=removed['body'],clock=removed['clock']),dial_witness=valid))
 return dict(all83dial_values_exhausted=True,survivors=survivors,conditional_deletion_witnesses=deletes,carry_dependencies_checked=True,core_size=len(atoms),entire_paid_key_space='83^49',independent='Explicitwheelrotationandall27literalemissions; inverse-domainlookupisnotused.')

def run():
 clock('stage5_calls_before');frozen(R/'FREEZE1144.json');frozen(R/'EYE_INPUT_SEAL1144.json');F=read(R/'FREEZE1144.json');I=read(R/'EYE_INPUT_SEAL1144.json');began=time.monotonic();rows=[];pending=[];d=descriptor(HOSTS[0])
 for route in F['routes']:
  calls=[]
  for kind,i,pp in [('Eye',None,ROOT/I['packet']['path'])]+[('null',x['case'],ROOT/x['input']['path']) for x in I['nulls']]:
   if time.monotonic()-began>=1200:pending.append(dict(route=route,kind=kind,case=i,reason='1200secondstagecap'));continue
   ct=prefix(read(pp)['ciphertext'],route['Hstar']);ip=G/f'inputs/route_{route["variant"]}_{kind}{i}.json';op=G/f'outputs/route_{route["variant"]}_{kind}{i}.json';write(ip,dict(ciphertext=ct));call_=call(route['variant'],ip,op);o=read(op);rec=dict(kind=kind,case=i,call=call_)
   if o['status']=='UNSAT':
    cert,check=core(d,route['variant'],ct);cp=G/f'outputs/route_{route["variant"]}_{kind}{i}_core.json';write(cp,cert);rec.update(core=pin(cp),core_check=check,first_death=o['first_death'])
   elif o['status']=='SAT':assert literal(d,route['variant'],o['key'],o['plaintext'])==ct;rec.update(selected_literal_reencrypts=True,key_count=o['key_count'])
   else:pending.append(dict(route=route,kind=kind,case=i,reason=o['status']))
   calls.append(rec);print('EYE_CALL',route['variant'],kind,i,call_['status'],flush=True)
  rows.append(dict(**route,calls=calls))
 if pending:write(R/'REQUEST_DRAFT_1144_READY.json',dict(status='READY',remaining=pending,freeze=pin(R/'FREEZE1144.json'),scope='UnresolvedcallsremainUNKNOWN; no model changes or automatic rerun.'))
 write(R/'EYE_OUTPUT_SEAL1144.json',dict(rows=rows,seconds=time.monotonic()-began,before_any_Eye_plaintext_readout=True,pending=pending));checkpoint('stage5 seal frozen Eye outputs and independent exhaustive cores')

def grade():
 from ck1144_readability import features,independent_features
 clock('stage5_readout_before');frozen(R/'EYE_OUTPUT_SEAL1144.json');rows=[];rates={r['variant']:r for r in read(R/'HORIZON_CALIBRATION1144.json')['rows']};readable=False
 for route in read(R/'EYE_OUTPUT_SEAL1144.json')['rows']:
  par=next((x for x in route['calls'] if x['kind']=='Eye'),None)
  if par is None:continue
  status=par['call']['status'];cal=rates[route['variant']];row=dict(host=route['host'],variant=route['variant'],route=route['route'],Hstar=route['Hstar'],status=status,verdict='EXACT_EXCLUSION' if status=='UNSAT' else 'SAT_LEAD' if status=='SAT' and route['route']=='EXACT_HORIZON_LEGALITY' else 'LEGAL_GATED_TEXT' if status=='SAT' else 'UNKNOWN',first_death=par.get('first_death'),core=par.get('core'),core_check=par.get('core_check'),random_iid=dict(survivors=cal['iid_survivors'],trials=64),random_tree_mask_conditioned=dict(survivors=cal['conditioned_survivors'],trials=64),null_statuses=[x['call']['status'] for x in route['calls'] if x['kind']=='null'],readable=False)
  if status=='SAT' and route['route']=='GATED_FULL_DECODE':
   o=read(ROOT/par['call']['output']['path']);a=features(o['plaintext']);b=independent_features(o['plaintext']);assert all(abs(a[k]-b[k])<1e-7 for k in a);row.update(A27_v3=a,readable=a['accepted_v3'],output=par['call']['output']);readable|=a['accepted_v3'];print('SEALED_GATED_EYE_TEXT',[''.join(ABC[x] for x in r) for r in o['plaintext']],flush=True)
  rows.append(row)
 write(R/'EYE_VERDICTS1144.json',dict(rows=rows,readable_Eye_text=readable,original_imports=1,scope='Exactexclusionsonlyforfrozennumericbank/publicphasegeometry/bodycharts/49paidkeydialsanddefinedcarry. Treecompatibilitydoesnotconfirmequalplaintextorstate. No broadercarry,cipherfamilyorplaintextclaim.'))
 if readable:write(R/'ALERT1144.json',dict(status='READABLE_GATED_EYE_OUTPUT',verdicts=pin(R/'EYE_VERDICTS1144.json'),action='Immediatelynotifyownerinthefinalanswer; noexternalpost/contact.'))
 clock('stage5_complete',readable_Eye_text=readable,verdicts=[r['verdict'] for r in rows]);checkpoint('stage5 final Eye verdicts random rates and gated readout')
if __name__=='__main__':globals()[sys.argv[1]]()
