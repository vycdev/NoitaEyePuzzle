"""Single public Eye import after pushed FREEZE1175, exact scoped puzzle calls.

A passed ciphertext-only gate releases one full Eye recovery call. Its exact
first-death localization stays inside the same frozen call and budget. Other
horizon verdicts are logical implications of that certificate, not extra Eye
recovery calls. If noRgate passed, each probe design gets the frozen ungated
legality horizons requested by the owner.
"""
from m101_1175_pipeline import *
from m101_1175_stage1 import control
from m101_1175_readability import score
SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
STAGE_END=START+dt.timedelta(seconds=11700)

def import_once():
 assert not (R/'EYE_IMPORT1175.json').exists(),'Original packet has already been consumed'
 for rel in ('results/c1k1_eye_run_20261102/generated/EYE_INPUT.json','results/redteam_invariant_1065_20261105/generated/packet1065.json'):
  p=ROOT/rel
  if p.is_file():
   raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;return json.loads(raw)['ciphertext'],dict(path=rel,sha256=SHA,bytes=len(raw),content_reads=1)
 p=ROOT/'data/derived/messages.json';raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();assert sha=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';x=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[x[n]['values'][1:] for n in names];canonical=(json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(canonical).hexdigest()==SHA
 return ct,dict(path=str(p.relative_to(ROOT)),source_sha256=sha,sha256=SHA,bytes=len(canonical),content_reads=1,public_packet_regenerated=True)

def room(cap):return (STAGE_END-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+20

def run(name,ct,h,tag,cap):
 if not room(cap):return dict(status='UNRUN_TIME_LIMIT',horizon=h,cap=cap,reason='Hard Stage5boundary does not leave the full frozen cap and sealing reserve.')
 spec=dict(name=name,ct=prefix(ct,h),first_death=True);r=call(spec,cap,'eye_'+tag+'_'+name+'_'+str(h));r['horizon']=h
 if r['status']=='SAT':
  o=read(ROOT/r['output']['path']);assert physical(name,o['key'],o['sigma'],o['plaintext'])==prefix(ct,h);r['independent_reencryption']=True
  if h==1027:
   r['A27_v3_report_only']=score(o['plaintext']);r['readable_candidate']=r['A27_v3_report_only']['accepted_v3'];print('FULL_SAT_TEXT',tag,name,json.dumps([''.join(ABC[a] for a in row) for row in o['plaintext']]),flush=True)
   if r['readable_candidate']:print('READABLE_CANDIDATE_REVIEW_REQUIRED',tag,name,flush=True)
 return r

def implied(row,h):
 if row['status']=='SAT':status='SAT'
 elif row['status']=='UNSAT' and row.get('first_death_cell') is not None:status='SAT' if h<row['first_death_cell'] else 'UNSAT'
 else:status='UNRUN_NO_IMPLICATION'
 return dict(horizon=h,status=status,derived_from_one_gated_full_call=True,first_death_cell=row.get('first_death_cell'),separate_solver_call=False,scope='Monotonic exactprefixlegality; SATdoesnotmeantrueplaintextrecovery. A largestSATprefixwitness is physically checked inside the exactconsumer.')

def main():
 clock('stage5_freeze_before');gate=read(R/'OWNER_GATE1175.json');names=read(R/'DECODE_PROBES1175.json')['selected'];gated=gate['status']=='PASS' and gate.get('rung')=='R';primary=gate.get('selected',names[0]);route='ONE_GATED_R_DECODE' if gated else 'CRIB_DRAFT_PLUS_UNGATED_LEGALITY' if gate['status']=='PASS' else 'UNGATED_LEGALITY'
 protocol=dict(route=route,primary=primary,probe_tested=names,packet_sha256=SHA,framing='933/959 canonical nine reset bodies, c0dropped;1027cells',input_allowlist=['results/c1k1_eye_run_20261102/generated/EYE_INPUT.json','results/redteam_invariant_1065_20261105/generated/packet1065.json','data/derived/messages.json'],known_facts='All9lengths/openingtree/mask,83labels,no adjacentdoubles,copied-core facts are known; no fresh ninthmessageclaim.',Eye_calls='IfRgatepasses, exactlyone full1027cellprimaryRcall, with deterministic exactfirstdeathbisection inside its900secondbudget;98/255verdictsarelogicalimplications. Otherwise eachprobetesteddesign at98,255,1027with600seconds percall. No language/objective/menuadaptation after access.',comparisons='4iid,4opening-conditioned randomstrings and4strictEye-parentnulls, eachat98,255,1027,120seconds percall; matchedsamehorizons forungateddesigns, primaryonly onRroute.',random_seeds_iid=list(range(1175600000,1175600004)),random_seeds_conditioned=list(range(1175600100,1175600104)),eye_parent_null_seeds=list(range(1175300000,1175300004)),caps=dict(Eye_gated=900,Eye_ungated=600,comparison=120,null_constructor=120,null_constructor_rerun=600),first_death='Exactbinaryprefixlocalization after UNSATwithinoriginalcall budget; everySATsubquery literallyreencrypts. Retain CAPPEDorbrackets if unresolved.',source_imports=1,stage5_end=STAGE_END.isoformat(),success='SATrequireslegalcompletekeyandliteralindependentre-encryption;UNSATisscopedexactfamilyimpossibility;CAPPEDandUNRUNneverrejections;A27v3reportonlyonfullSAT;readreturnedfulltexts immediately.',gate=pin(R/'OWNER_GATE1175.json'),code=[pin(p) for p in sorted((ROOT/'scripts').glob('m101_1175_*.py'))])
 write(R/'FREEZE1175.json',protocol)
 if gate['status']=='PASS' and not gated:write(R/'CRIB_MENU_DRAFT_1175_READY.json',dict(design=primary,rung=gate['rung'],cap=600,grading=read(R/'DECODER_FREEZE1175.json')['gate_rule'],menu=None,kind='Weakeropening-cribgate; no ciphertext-onlycredit.'))
 checkpoint('FREEZE1175 single Eye import and fixed legality comparisons')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main']).returncode==0
 ct,receipt=import_once();assert list(map(len,ct))==L;cache=G/'inputs/eye_once.json';write(cache,dict(ciphertext=ct));write(R/'EYE_IMPORT1175.json',receipt|dict(freeze_commit=commit,freeze_pushed=True,route=route,cache=pin(cache)))
 nulls=[]
 for i,seed in enumerate(range(1175300000,1175300004)):
  ip=G/f'inputs/eye_nullbuild_{i}.json';op=G/f'outputs/eye_nullbuild_{i}.json';write(ip,dict(parent=ct,seed=seed));m=control('scripts/m101_1175_inputs.py',[ip,op],'eye_nullbuild_'+str(i));x=read(op) if op.exists() and m['reason']=='EXIT' else dict(status='CAPPED');nulls.append(dict(seed=seed,status=x['status'],artifact=pin(op) if op.exists() else None,monitor=m,seed_replayed=x.get('seed_replayed',False),changes=x.get('certificate',{}).get('changes')))
 write(R/'EYE_PARENT_NULLS1175.json',dict(rows=nulls));results=[]
 for name in ([primary] if gated else names):
  if gated:
   full=run(name,ct,1027,'eye',900);eyes=[implied(full,98),implied(full,255),full]
  else:eyes=[run(name,ct,h,'eye',600) for h in (98,255,1027)]
  row=dict(id=name,route=route,eye=eyes,iid=[],opening_conditioned=[],parent_null=[])
  for kind,base in [('iid',1175600000),('opening_conditioned',1175600100)]:
   for i in range(4):
    packet=random_packet(base+i,kind=='opening_conditioned');assert packet==random_packet(base+i,kind=='opening_conditioned');row[kind].append(dict(seed=base+i,verdicts=[run(name,packet,h,kind+'_'+str(i),120) for h in (98,255,1027)],seed_replayed=True))
  for i,n in enumerate(nulls):
   row['parent_null'].append(dict(seed=n['seed'],verdicts=[run(name,read(ROOT/n['artifact']['path'])['ciphertext'],h,'parent_null_'+str(i),120) for h in (98,255,1027)] if n['status']=='PASS' else [dict(horizon=h,status='UNRUN_NULL_UNAVAILABLE') for h in (98,255,1027)]))
  results.append(row);write(R/'EYE_VERDICTS1175.json',dict(rows=results,route=route,original_imports=1,other_probe_designs='UNRUN_GATED_ROUTE' if gated else None))
 # Closeout may use these pins but must not reopen/hash Eye-bearingpayloads.
 payload=[]
 for folder in ('inputs','outputs'):
  for p in sorted((G/folder).glob('eye*')):payload.append(pin(p))
 write(R/'EYE_PAYLOAD_PINS1175.json',dict(files=payload,stage5_only_hashes=True,all_returned_SAT_keys_independently_reencrypted=True,original_imports=1))
 clock('stage5_complete',route=route);checkpoint('stage5 frozen Eye verdicts and all matched horizon controls')
if __name__=='__main__':main()
