"""One frozen public puzzle import; exact legality and matched comparisons."""
from zs1167_ladder import *
from zs1167_inputs import random_packet,parent_null
from zs1167_score import reflected
# Named definition only: no upstream module import and no Eye access here.
defs(ROOT/'scripts/cm1164_measure.py',{'eye_import'},globals())
HORIZONS=[49,98,255,1027]
def main():
 clock('stage4_before');df=read(R/'DECODER_FREEZE1167.json')
 for rel in ('scripts/zs1167_native.cpp','scripts/zs1167_solver.py','scripts/zs1167_inputs.py','scripts/zs1167_score.py','scripts/zs1167_run.py','scripts/zs1167_common.py','scripts/zs1167_ladder.py','scripts/zs1167_gate.py'):
  assert pin(ROOT/rel)==next(v for v in df['code'] if v['path']==rel),'Frozen numerical code changed'
 assert pin(G/'zsucc')==read(R/'PREPLANT_VALIDATION1167.json')['executable']
 gate=read(R/'OWNER_GATE1167.json');gr=gate.get('rows',[]);rpass=next((g for g in gr if g.get('authorizes_ciphertext_only_Eye')),None);cpass=next((g for g in gr if g['status']=='GATE_PASS' and g['rung']!='R'),None)
 if cpass and not rpass:
  write(R/'CRIB_MENU_DRAFT_1167_READY.json',dict(status='READY',model=cpass['model'],rung=cpass['rung'],submitted=False,reason='Only crib rung gated; no inventedEyecriborcandidate menu.'));write(R/'EYE_VERDICTS1167.json',dict(route='CRIB_MENU_DRAFT_ONLY',rows=[],summaries={},readable_eye_text=False,Eye_content_reads=0));write(R/'FREEZE1167.json',dict(route='CRIB_MENU_DRAFT_ONLY',Eye_content_reads=0,gate=pin(R/'OWNER_GATE1167.json')));checkpoint('FREEZE1167 crib-only gate no Eye menu invented');return
 route='GATED_R_DECODE' if rpass else 'UNGATED_EXACT_LEGALITY';horizons=[1027] if rpass else HORIZONS
 freeze=dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',route=route,models=[rpass['model']] if rpass else ['M1','M2'],rung='R',supplied_naming=False,known_plaintext=0,model_code=[pin(ROOT/p) for p in ('scripts/zs1167_native.cpp','scripts/zs1167_solver.py','scripts/zs1167_run.py','scripts/zs1167_inputs.py','scripts/zs1167_score.py','scripts/zs1167_eye.py','scripts/zs1167_null.py')],executable=pin(G/'zsucc'),decoder=pin(R/'DECODER_FREEZE1167.json'),selector=pin(R/'ORIENTATION_SELECTOR1167.json'),gate=pin(R/'OWNER_GATE1167.json'),public_packet_sha256=PACKET_SHA,source_reads=1,horizons=horizons,Eye_cap_seconds=600,comparison_cap_seconds=300,per_packet_budget='One full600secondRdecode, identical to the gatedsetting;fullcomparison300seconds.' if rpass else 'Shared across four horizons: 2percent49,3percent98,10percent255,85percentfull. Capped earlier query followed by stronger horizon. LogicalUNSAT propagates to larger horizons. Larger independentlyreencryptedprefixes certify shorter horizons;originalquery statuses retained. No unfinished query is regraded as rejection.',query_order='All four horizons for each Eye model first; comparison horizons then increase round-robin bycase/model; all per-packet caps honored, Stage4absolute190minlimit and20mincloseout reserve. Unrun queries explicitly unknown, neverzero.',parent_null_seeds=list(range(1167300000,1167300004)),random_iid_seeds=list(range(1167600000,1167600008)),random_conditioned_seeds=list(range(1167600100,1167600108)),random_law='1164constructor:iiduniform83;or1151sequentialallowedcolour openings,mask,forks,no doubles,withoutcopies. No redraw or result conditioning.',parent_null_law='Identical1164strict4cellblockshuffle;alloriginaldetectedwindows/borders/first49/forks/bodyhistograms/nodoubles,>=30changedcells,notcommonrename;10000attemptcap. ExactseedreplayinsideauthorizedEyestage.',adjacency_shortcut='Exactuniversalno-doublecertificatecheckedbeforetimeguard;noneoftheseresultsusesunboundedsearch. AprovedadjacentequalityremainsUNSATevenifotherqueriesaretime-limited.',nulls_reported='At each model/horizon all4parentnull,8iid,8openingconditioned denominators, including caps/unrun as rate intervals.',language='A27v3scoresbothM1reflectionsreportonlyoncompletephysicallyverifiedEyeplaintext;noorientationselectionorfit. Readablefulltextstopsworkandisreported.',prior_used='All-ninepubliclengths,83labels,no-doubles,openingrelationships,49mask,copycorediagnostics,1164commutingcountsand49celllegalitywitnessalreadyknown. Predictionunexaminedhere:exactM1/M2legality/readabilityunderthisfrozendecoder. Noheld-outmessageclaim.',time_limit_utc=(START+dt.timedelta(seconds=11400)).isoformat(),memory_bytes=6*1024**3,numerical_workers=1)
 write(R/'FREEZE1167.json',freeze);checkpoint('FREEZE1167 model horizons seeds selector and budgets before one Eye import');assert subprocess.check_output(['git','show','origin/main:results/zsucc_1167_20261107/FREEZE1167.json'])==(R/'FREEZE1167.json').read_bytes()
 assert not (R/'EYE_IMPORT_STARTED1167.json').exists();write(R/'EYE_IMPORT_STARTED1167.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),source_reads=1));ct,source=eye_import();ip=G/'inputs/EYE_INPUT1167.json';write(ip,dict(ciphertext=ct));write(R/'EYE_INPUT_SEAL1167.json',dict(source=source,packet=pin(ip),one_import=True))
 packets=[dict(kind='Eye',case=0,ciphertext=ct)]
 # Build/replay parent nulls in this same authorized stage, without any reimport.
 for case,seed in enumerate(freeze['parent_null_seeds']):
  clock('Eye_null_constructor',case=case);np=G/f'inputs/eye_parentnull{case}.json'
  mon=child('scripts/zs1167_null.py',[ip,np,seed],120,'eye_null_constructor'+str(case));x=read(np) if mon['reason']=='EXIT' else dict(status='CAPPED',reason=mon['reason']);packets.append(dict(kind='parent_null',case=case,seed=seed,ciphertext=x.get('ciphertext'),construction=x.get('certificate',x),input_pin=pin(np) if np.exists() else None))
 for conditioned in (False,True):
  kind='opening_conditioned' if conditioned else 'iid';seeds=freeze['random_conditioned_seeds' if conditioned else 'random_iid_seeds']
  for case,seed in enumerate(seeds):
   cy=random_packet(seed,conditioned);assert cy==random_packet(seed,conditioned);np=G/f'inputs/eye_{kind}{case}.json';write(np,dict(seed=seed,ciphertext=cy));packets.append(dict(kind=kind,case=case,seed=seed,ciphertext=cy,input_pin=pin(np)))
 rows=[];stopped=False
 jobs=[(hi,h,packet,model) for packet in packets if packet['kind']=='Eye' for model in freeze['models'] for hi,h in enumerate(horizons)]
 jobs += [(hi,h,packet,model) for hi,h in enumerate(horizons) for packet in packets if packet['kind']!='Eye' for model in freeze['models']]
 for hi,h,packet,model in jobs:
  kind=packet['kind'];case=packet['case'];tag=f'eye_{model}_{kind}{case}_h{h}';totalcap=600 if kind=='Eye' else 300;cap=totalcap if rpass else totalcap*[.02,.03,.10,.85][hi]
  clock('Eye_horizon_before',model=model,kind=kind,case=case,horizon=h,cap=cap)
  previous=next((r for r in reversed(rows) if r['model']==model and r['kind']==kind and r['case']==case),None)
  if previous and previous['status']=='UNSAT':o=dict(status='UNSAT',reason='MonotoneextensionofprovedUNSATprefix',inferred_from_horizon=previous['horizon'],seconds=0)
  elif packet['ciphertext'] is None:o=dict(status='CAPPED',reason='Frozenparentnullconstructorcap',seconds=0)
  elif stopped:o=dict(status='UNRUN_READABLE_STOP',reason='ReadableEyecandidatealreadyreported')
  elif any(a==b for body in prefix(packet['ciphertext'],h) for a,b in zip(body,body[1:])):
   cy=prefix(packet['ciphertext'],h);where=next((b,t,row[t]) for b,row in enumerate(cy) for t in range(1,len(row)) if row[t]==row[t-1]);o=dict(status='UNSAT',reason='Independentuniversalno-doublecertificate',adjacent_equality=where,proof='xnext-x=e[a]+B[next]cannotzero because-e[a]isoutsideentireB.',seconds=0)
  elif (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+5>11400:o=dict(status='UNRUN_TIME_LIMIT',reason='Stage4absolute190minlimit',seconds=0)
  else:
   cy=prefix(packet['ciphertext'],h);sp=dict(ciphertext=cy,model=model);o,s,raw=call(sp,cap,tag)
   if o['status']=='SAT' and h==1027:
    o=orient(o,sp,eye=True);verify(o['key'],o['plaintext'],cy);write(G/f'outputs/{tag}.scored.json',o)
    if kind=='Eye' and any(sc['accepted_v3'] for sc in o['orientation_scores']):
     alert=dict(model=model,reflection_report_keys=[variant['key'] for variant in ([o,reflected(o)] if model=='M1' else [o])],reflection_report_plaintexts=[[''.join(ABC[a] for a in body) for body in variant['plaintext']] for variant in ([o,reflected(o)] if model=='M1' else [o])],plaintext=[''.join(ABC[a] for a in body) for body in o['plaintext']],key=o['key'],orientation_scores=o['orientation_scores'],output=pin(G/f'outputs/{tag}.scored.json'),freeze=pin(R/'FREEZE1167.json'),exact_reencryption=True);write(R/'READABLE_ALERT1167.json',alert);stopped=True
  rows.append(dict(model=model,kind=kind,case=case,horizon=h,seed=packet.get('seed'),**compact(o)))
  # A completed legal key for a longer physical prefix also certifies
  # every shorter horizon, while the original query status is preserved.
  for row in rows:
   strongest=max((x.get('certified_prefix',x['horizon'] if x['status']=='SAT' else 0) for x in rows if (x['model'],x['kind'],x['case'])==(row['model'],row['kind'],row['case'])),default=0)
   if strongest>=row['horizon'] and row['status']!='SAT':
    assert row['status']!='UNSAT','FAILED_CONTROL: SATphysicalprefix contradicts an UNSAT verdict'
    row.update(query_status=row.get('query_status',row['status']),status='SAT',logical_from_certified_prefix=strongest)
  summaries={}
  for mm in freeze['models']:
   summaries[mm]={}
   for hh in horizons:
    rr=[r for r in rows if r['model']==mm and r['horizon']==hh];entry={}
    for kk,N in [('Eye',1),('parent_null',4),('iid',8),('opening_conditioned',8)]:
     q=[r for r in rr if r['kind']==kk];co=collections.Counter(r['status'] for r in q);missing=N-len(q);co['UNRUN_PENDING']=missing;entry[kk]=dict(N=N,counts=dict(co),SAT_rate_bounds=[co['SAT']/N,(N-co['UNSAT'])/N])
    summaries[mm][str(hh)]=entry
  write(R/'EYE_VERDICTS1167.json',dict(route=route,rows=rows,summaries=summaries,readable_eye_text=stopped))
 # Eye-derived bytes are authenticated only here, never reopened at closeout.
 pins=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and 'eye' in p.name.lower():pins.append(pin(p))
 write(R/'EYE_STAGE_ARTIFACTS1167.json',dict(files=pins,source_content_reads=1,hashes_taken_inside_authorized_stage4=True))
 with (ROOT/'notes/ZSUCC_20261107.md').open('a') as f:f.write('\nStage 4: one publicEyeimport after pushed FREEZE1167. Route '+route+'. ReadableEye='+str(stopped)+'. Per-horizon rates preserve every capped/unrun comparison as unknown.\n')
 clock('stage4_complete',readable=stopped);checkpoint('stage4 frozen Eye exact legality and matched horizon comparisons')
if __name__=='__main__':main()
