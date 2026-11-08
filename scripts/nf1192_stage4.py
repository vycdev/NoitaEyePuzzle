from nf1192_common import *
from nf1192_controls import grade,spec_for
from nf1192_menu import decoy,key,geometry
from nf1192_prefilter import public_reset_prefilter

def score_sat(r,tag,ct):
 if r['status']!='SAT':return None
 o=read(ROOT/r['output']['path']);assert replay(host('LP'),o['plaintext'],o['sigma'],o['h'])==ct
 op=G/f'outputs/readability_{tag}.json';assert child('scripts/nf1192_readability.py',[ROOT/r['output']['path'],op],60,'readability_'+tag)['reason']=='EXIT';sc=read(op);texts=[''.join(ABC[a] for a in row) for row in o['plaintext']]
 if sc['accepted_v3']:
  alert=dict(exact_text=texts,rule='Binary LP PROUHET13: T_b(j,a)=body_chart_b(rank_j((a+1)^5 mod83)), j advances1+h[a], reset at cell49 to(49-ALIGN[b])mod13, shared arbitrary83glyph naming.',sigma=o['sigma'],h=o['h'],readability=sc,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),exact_reencryption=True);write(R/'ALERT1192.json',alert);print('ALERT_READABLE_EYE',json.dumps(alert),flush=True)
 return dict(A27v3_report_only=sc,readable=sc['accepted_v3'],fulltext=texts,exact_reencryption=True)
def power(cap,rung,engine):
 ip=G/'inputs/power_build.json';op=G/'outputs/power_build.json';write(ip,dict(rung=rung,engine=engine));assert child('scripts/nf1192_powerbuild.py',[ip,op],330,'power_build')['reason']=='EXIT';pp=read(op);write(R/'MENU_POWER_INPUT_SEAL1192.json',pp);rows=[]
 for p in pp['rows']:
  for z,sp in enumerate(p['specs']):
   if (START+dt.timedelta(minutes=195)-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+60:
    rows.append(dict(case=p['case'],entry=z,result=dict(status='NOT_RUN_TIME_LIMIT',output=None)));continue
   r=call(read(ROOT/sp['path']),cap,f'power_{p["case"]}_{z}');rows.append(dict(case=p['case'],entry=z,result=r));write(G/'outputs/POWER_PROGRESS1192.json',dict(rows=rows,sealed_ungraded=True))
 write(R/'MENU_POWER_OUTPUT_SEAL1192.json',dict(outputs=[dict(case=v['case'],entry=v['entry'],output=v['result']['output'],status=v['result']['status']) for v in rows],all256sealed_before_labels=len(rows)==256 and all(v['result']['status']!='NOT_RUN_TIME_LIMIT' for v in rows),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 labels=read(ROOT/pp['labels']['path'])['labels'];summary=[]
 for label in labels:
  rr=[v for v in rows if v['case']==label['case']];true=rr[label['true_index']];a=read(ROOT/label['answer']['path']);g=grade(true['result'],a);dd=[v for v in rr if v['entry']!=label['true_index']];counts=dict(collections.Counter(v['result']['status'] for v in dd));summary.append(dict(case=label['case'],true_entry=label['true_index'],true_status=true['result']['status'],true_grade=g,decoys=counts,seconds=true['result'].get('seconds'),true_output=true['result']['output']))
 wins=sum(v['true_grade']['success'] for v in summary);decoyok=all(v['decoys'].get('SAT',0)==0 and v['decoys'].get('NOT_RUN_TIME_LIMIT',0)==0 for v in summary);result=dict(status='POWERED' if wins>=3 and decoyok else 'MENU_UNPOWERED',wins=wins,plants=4,entries_per_plant=64,cap=cap,decoys_no_SAT=decoyok,rows=summary,all_outputs_sealed_before_grading=True,unrun_time_limit=sum(v['result']['status']=='NOT_RUN_TIME_LIMIT' for v in rows));write(R/'MENU_POWER1192.json',result);return result

def tail():
 clock('stage4_absorbing_tail');checkpoint('stage4 menu result checkpoint before absorbing R calls');picks=read(R/'PICK_FREEZE1192.json')['picks'];pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets'];rows=[]
 for p in pp:
  remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
  if remaining<1800+240:rows.append(dict(case=p['case'],rung='R',engine=picks['R'],result=dict(status='NOT_RUN_TIME_LIMIT',reason='A full1800s cap plus240s replay/documentation reserve does not fit the hard deadline.')));continue
  a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,'R',picks['R']),1800,f'tail_R_{p["case"]}');r['grade']=grade(r,a);rows.append(dict(case=p['case'],rung='R',engine=picks['R'],result=r));write(R/'TAIL1192.json',dict(rows=rows))
 write(R/'TAIL1192.json',dict(rows=rows));clock('stage4_complete');checkpoint('stage4 frozen literal menu power checks Eye comparison and absorbing R caps')
def main():
 clock('stage4_start');gate=read(R/'OWNER_GATE1192.json');dev=read(R/'DEVELOPMENT1192.json');rung=gate['rung'] if gate['status'] in ('PASS','REUSED_PASS_C12') else 'C12';engine=gate['engine'] if rung==gate['rung'] and gate['status']=='PASS' else 'A'
 if rung=='R':
  write(R/'FREEZE1192.json',dict(before_Eye_bytes=True,route='ONE_GATED_R',rung='R',engine=engine,cap=900,gate=pin(R/'OWNER_GATE1192.json'),packet_sha256_metadata_only=SHA,success='Full legal exact-reencrypting key; frozen A27v3 reports readability without selecting a key. One Eye attempt only.'));checkpoint('FREEZE1192 gated ciphertext-only route before Eye bytes')
  raw=(ROOT/'generated/m101_1175/inputs/eye_once.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];r=call(dict(model=host('LP'),ct=ct,engine=engine),900,'Eye_R');r['readability']=score_sat(r,'Eye_R',ct);write(R/'EYE1192.json',dict(route='R',result=r,readable=bool(r.get('readability') and r['readability']['readable'])));tail();return
 # Reuse passed1191prefilter code after its complete synthetic finite controls.
 op=G/'outputs/prefilter_controls.json';assert child('scripts/nf1192_prefilter.py',[op],60,'prefilter_controls')['reason']=='EXIT';write(R/'PREFILTER1192.json',read(op))
 mp=G/'outputs/menu_build.json';assert child('scripts/nf1192_menu.py',[rung,mp],120,'menu_build')['reason']=='EXIT';menu=read(mp)
 # Timed32decoy pilot uses an exposed synthetic packet only.
 pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets'];a=read(ROOT/pp[0]['packet']['answer']['path']);pilot=[]
 for z in range(32):
  cr=decoy(1192558000+z,rung);r=call(dict(model=a['model'],ct=a['ciphertext'],crib=cr,engine=engine,lookahead=2),30,f'menu_pilot_{z}');pilot.append(dict(case=z,result=r));write(R/'MENU_PILOT1192.json',dict(rows=pilot,synthetic_only=True))
 wins=[v for v in dev['rows'] if v['rung']==rung and v['result']['grade']['success']]
 if not wins:wins=[v for v in read(ROOT/'results/phaseprop_1191_20261108/DEVELOPMENT1191.json')['rows'] if v['rung']==rung and v['result']['grade']['success']]
 slow=max(v['result']['seconds'] for v in wins);pilotmax=max(v['result']['monitor']['seconds'] for v in pilot);gatecap=gate['cap'] if gate['status'] in ('PASS','REUSED_PASS_C12') else read(ROOT/'results/phaseprop_1191_20261108/OWNER_GATE1191.json')['cap'];cap=min(gatecap,max(8,math.ceil(2*slow+2),math.ceil(4*pilotmax+2)));M=min(menu['unique'],256,max(1,math.floor(1980/(2*(cap+.5)))));entries=menu['entries'][:M];seen={key(e['crib']) for e in entries};decoys=[]
 for z in range(M):
  cr=decoy(1192559000+z,rung,seen);seen.add(key(cr));decoys.append(dict(id=f'D{z}',crib=cr,seed=1192559000+z))
 fp=G/'inputs/frozen_menu.json';write(fp,dict(real=entries,decoy=decoys));write(R/'MENU1192.json',{k:v for k,v in menu.items() if k!='entries'}|dict(frozen=pin(fp),entries_each=M,cap=cap,pilot_max_seconds=pilotmax,slowest_exposed_solve=slow,per_bank_retained=dict(collections.Counter(e['bank'] for e in entries))))
 freeze=dict(before_Eye_bytes=True,route='LITERAL_OPENING_MENU',rung=rung,engine=engine,menu=pin(fp),metadata=pin(R/'MENU1192.json'),gate=pin(R/'OWNER_GATE1192.json') if gate['status'] in ('PASS','REUSED_PASS_C12') else pin(ROOT/'results/phaseprop_1191_20261108/OWNER_GATE1191.json'),cap=cap,entries_each=M,eye_menus_worst_seconds=2*M*(cap+.5),eye_menu_budget_seconds=2100,plant_seeds=list(range(1192500000,1192500004)),decoy_seeds='1192550000+1000*plant+0..62; pilot1192558000..31; Eye decoy1192559000+',power_rule='Each true opening inserted among63unigram decoys, 4fresh plants. At least3/4 true entries >=1007/1027 with exact physical re-encryption; all252decoys UNSAT or CAPPED. Seal all256before grading. Fewer than3true successes or a decoy SAT means MENU_UNPOWERED and Eye packet remains unopened.',prefilter='After one packet import use only public-phase cell0 equality partition and the frozen shared-opening geometry. A failed necessary prefilter counts UNSAT with certificate; no target scores, mutations or replenishment of truncated menu.',success='Count full exact-reencrypting SAT keys, UNSAT and CAPPED separately. MENU_EXCESS iff real SAT >= decoy SAT +2. A27v3 report-only, frozen accepted_v3 for readable alerts. No broad model exclusion from a finite menu.',margin=2,packet_sha256_metadata_only=SHA,binary=pin(active_binary() if engine=='N' else ROOT/'generated/pp1191/pp1191_solver'),scientific_code=[pin(ROOT/f'scripts/nf1192_{x}.py') for x in ('driver','menu','powerbuild','controls','prefilter','readability','common')],tail='R pick, dev0 then dev1, single1800s cap each while full cap plus240s closeout fits. No additional Eye fits.');assert freeze['eye_menus_worst_seconds']<=2100;write(R/'FREEZE1192.json',freeze);checkpoint('FREEZE1192 literal menu decoys caps success rule before Eye bytes')
 power0=power(cap,rung,engine)
 if power0['status']!='POWERED':write(R/'EYE1192.json',dict(route='LITERAL_OPENING_MENU',status='MENU_UNPOWERED',Eye_bytes_read=False,real_counts={},decoy_counts={},readable=False));tail();return
 raw=(ROOT/'generated/m101_1175/inputs/eye_once.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;ep=G/'inputs/eye1192.json';write(ep,dict(ct=ct));write(R/'EYE_IMPORT1192.json',dict(source_sha256=SHA,packet=pin(ep),after_power=True,after_freeze=pin(R/'FREEZE1192.json')));rows=[]
 for kind,ee in [('real',entries),('decoy',decoys)]:
  for z,e in enumerate(ee):
   assert geometry(e['crib']);pre=public_reset_prefilter(e['crib'],ct)
   if not pre['pass_prefilter']:r=dict(status='UNSAT',public_phase_certificate=pre)
   else:r=call(dict(model=host('LP'),ct=ct,crib=e['crib'],engine=engine,lookahead=2),cap,f'Eye_{kind}_{z}');r['readability']=score_sat(r,f'Eye_{kind}_{z}',ct)
   rows.append(dict(kind=kind,index=z,id=e['id'],result=r));counts={k:dict(collections.Counter(v['result']['status'] for v in rows if v['kind']==k)) for k in ('real','decoy')};write(R/'EYE1192.json',dict(route='LITERAL_OPENING_MENU',rung=rung,entries_each=M,cap=cap,rows=rows,real_counts=counts['real'],decoy_counts=counts['decoy'],label='MENU_EXCESS' if counts['real'].get('SAT',0)>=counts['decoy'].get('SAT',0)+2 else 'NO_MENU_EXCESS',margin=2,readable=(R/'ALERT1192.json').exists()))
 tail()
if __name__=='__main__':tail() if len(sys.argv)>1 and sys.argv[1]=='tail' else main()
