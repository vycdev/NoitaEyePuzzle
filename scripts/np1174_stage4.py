"""One framed public Eye import, after the pushed legality protocol."""
from np1174_pilot import *
from np1174_nulls import strict_eye_null,random_packet
from np1174_independent import replay
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
END=START+dt.timedelta(seconds=11400)

def import_once():
 # Original source imported once. All subsequent calls use this local packet.
 candidate=ROOT/'data/derived/messages.json';raw=candidate.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 x=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[x[n]['values'][1:] for n in names];canonical=(json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(canonical).hexdigest()==PACKET_SHA;return ct,dict(source=dict(path=str(candidate.relative_to(ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),framed_sha256=PACKET_SHA,original_source_reads=1)

def main():
 clock('stage4_start');decoder=read(R/'DECODER_FREEZE1174.json');assert pin(G/'np1174_native')==decoder['native_binary'];
 for p in decoder['dependency_files']:assert pin(ROOT/p['path'])==p
 for p in decoder['catalogue_files']:assert pin(ROOT/p['path'])==p
 for p in decoder['code']:
  if Path(p['path']).name in ('np1174_native.cpp','np1174_models.py','np1174_solver.py','np1174_common.py','np1174_independent.py'):assert pin(ROOT/p['path'])==p
 assert not (R/'EYE_IMPORT1174.json').exists();gates=read(R/'OWNER_GATE1174.json')['rows'];designs=['POLEFIX17','TRIADIC17'];passed=[g for g in gates if g['status'].startswith('PASS')];rpassed=[g for g in passed if g['rung']=='R']
 available=(END-dt.datetime.now(dt.timezone.utc)).total_seconds()-180
 prefix98,prefix255=(30,90) if available>=14*135 else (15,20)
 fullcap=max(15,min(300,int(available/14)-prefix98-prefix255))
 legality_caps={98:prefix98,255:prefix255,1027:fullcap}
 freeze=dict(designs=designs,horizons=[98,255,1027],legality_caps=legality_caps,cap_sizing='Before Eye import allocate30s at98and90s at255; all remaining Stage4budget minus180s reserve goes equally to14full-horizon calls, ceiling300s. Late fallback uses15s/20s prefix caps. All seven packets and both designs get identical caps at a horizon; pushed values immutable.',plant_decoder_freeze=pin(R/'DECODER_FREEZE1174.json'),route='SINGLE_GATED_R_DECODE' if rpassed else 'CRIB_DRAFT_AND_UNGATED_LEGALITY' if passed else 'UNGATED_LEGALITY_ONLY',gate=pin(R/'OWNER_GATE1174.json'),R_selection=rpassed[0]['design'] if rpassed else None,framing='933/959, c0 dropped, nine body resets',packet_sha256=PACKET_SHA,previously_exposed='All9lengths, openings, no adjacent doubles, mask and copied patterns already known; no held-out message claim',unexamined_prediction='Exact naming-free phase-image legality at98/255/1027 compared to identical matched/random calls; no statistical SAT anomaly claim from2controls',null_seeds=[1174300000,1174300001],random_iid=[1174600000,1174600001],random_conditioned=[1174600004,1174600005],parent_null='Unchanged1084 strict copy-preserving block shuffle, no truth/key conditioning',rule='SAT only with independently replayed legal key. CAPPED is UNKNOWN. Full UNSAT excludes only the stated design; Eye-specific contrast requires random/null verdicts. First witness only, no language optimization. Read every returned plaintext.',code=[pin(p) for p in sorted((ROOT/'scripts').glob('np1174_*')) if p.suffix in ('.py','.cpp')])
 write(R/'FREEZE1174.json',freeze)
 cribpassed=[g for g in passed if g['rung']!='R']
 if cribpassed:write(R/'CRIB_MENU_DRAFT_1174_READY.json',dict(submitted=False,menu=None,designs=[dict(design=g['design'],rung=g['rung']) for g in cribpassed],rule='No crib menu or guessed Eye opening is run in this step; a separately frozen menu and planted gate would be required',gate=pin(R/'OWNER_GATE1174.json')))
 checkpoint('FREEZE1174 before single framed Eye import')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main']).returncode==0
 ct,receipt=import_once();write(G/'inputs/eye_once.json',dict(ct=ct));write(R/'EYE_IMPORT1174.json',receipt|dict(freeze_commit=commit))
 gatedtexts=[]
 if rpassed:
  name=rpassed[0]['design'];o,r=call(dict(name=name,ct=ct,crib=None),'eye_gated_R_'+name,900);write(R/'EYE_GATED_DECODE1174.json',r)
  if o['status']=='SAT':
   assert replay(name,o['key'],o['sigma'],o['plaintext'])==ct;gatedtexts.append(dict(design=name,kind='gated_R',horizon=1027,text=[''.join(ABC[a] for a in row) for row in o['plaintext']]));print('RETURNED_TEXT_GATED',json.dumps(gatedtexts[-1]),flush=True)
 packets=[('eye',ct,None)];nullreceipts=[]
 for i,seed in enumerate(freeze['null_seeds']):

  try:
   null,cert=strict_eye_null(ct,seed);null2,cert2=strict_eye_null(ct,seed);assert null==null2 and cert==cert2;packets.append(('parent_'+str(i),null,seed));nullreceipts.append(cert)
  except RuntimeError as e:
   packets.append(('parent_'+str(i),None,seed));nullreceipts.append(dict(seed=seed,status='CONSTRUCTOR_CAPPED',reason=str(e)))
 for cond in (False,True):
  for seed in freeze['random_conditioned'] if cond else freeze['random_iid']:
   a=random_packet(seed,cond);assert a==random_packet(seed,cond);packets.append((('conditioned_' if cond else 'iid_')+str(seed),a,seed))
 write(R/'EYE_PARENT_NULLS1174.json',nullreceipts);rows=[];text=gatedtexts.copy()
 # Prefix-major schedule gives every design and comparison the same horizons.
 for h in freeze['horizons']:
  cap=legality_caps[h]
  for name in designs:
   for kind,a,seed in packets:
    if (END-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+5:
     rows.append(dict(design=name,horizon=h,kind=kind,seed=seed,status='UNRUN_TIME_LIMIT'));continue

    if a is None:
     rows.append(dict(design=name,horizon=h,kind=kind,seed=seed,status='UNRUN_NULL_CONSTRUCTOR_CAP'));continue
    p=prefix(a,h);o,r=call(dict(name=name,ct=p),f'legality_{name}_{kind}_{h}',cap);r.update(design=name,horizon=h,kind=kind,seed=seed)
    if o['status']=='SAT':
     assert replay(name,o['key'],o['sigma'],o['plaintext'])==p;r['independent_reencryption']=True;strings=[''.join(ABC[v] for v in row) for row in o['plaintext']];text.append(dict(design=name,kind=kind,horizon=h,text=strings));print('RETURNED_TEXT',json.dumps(text[-1]),flush=True)
    rows.append(r);write(R/'EYE_LEGALITY1174.json',dict(rows=rows));write(G/'outputs/all_returned_eye_text.json',text)
 write(R/'EYE_LEGALITY1174.json',dict(rows=rows));write(R/'EYE_TEXT_REVIEW1174.json',dict(returned=len(text),artifact=pin(G/'outputs/all_returned_eye_text.json'),executor_read_required=True));clock('stage4_complete');checkpoint('stage4 Eye legality against matched and random controls')
if __name__=='__main__':main()
