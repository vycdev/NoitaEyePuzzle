"""Fresh practice-puzzle ladder, sealed outputs and owner-rule grading."""
from zs1167_run import *
from zs1167_score import orient,score

def freeze():
 clock('stage2_freeze');pv=read(R/'PREPLANT_VALIDATION1167.json');assert pv['status']=='PASS' and pin(ROOT/'scripts/zs1167_native.cpp')==pv['solver_source'] and pin(G/'zsucc')==pv['executable'];assert read(R/'CONTROLS1167.json')['status']=='PASS';assert all(r['passes'] for r in read(R/'COUNTGATE1167.json')['rows']);assert read(R/'ORIENTATION_SELECTOR1167.json')['status']=='FROZEN_BEFORE_ANY_PLANT_GRADE'
 sat_ready=(R/'SAT_DISPOSITION1167.json').exists() and read(R/'SAT_DISPOSITION1167.json').get('selected_for_fresh_ladder',False)
 write(R/'DECODER_FREEZE1167.json',dict(K_backend='successor_sat' if sat_ready else 'native',SAT_companion=pin(R/'SAT_DISPOSITION1167.json') if (R/'SAT_DISPOSITION1167.json').exists() else None,status='FROZEN_BEFORE_FRESH_PLANTS',model_equation='x_t=sigma^-1(c_t), x0=B[a0]; x_next=x+e[a]+B[a_next]; d[a]=e[a]+B[a]. e[a] avoids negated entire readerbank, guaranteeing no doubles for every source. All nine bodies reset s=0.',models=dict(M1='B[a]=3a;unknown27successorsand83glyphcoordinates',M2='Unknowninjective27readerbank,unknownsuccessorsandglyphcoordinates;paid83P27;no source permutation optimization; no-cribM2choosesfirstunusednamedletter, an exact source-renaming symmetry, disabledforcompletekeyenumeration; unknownnamingM2normalizesB0=0,B1=3usingtheprovedaffinecoordinategauge'),solver='Chronological first-occurrence e and glyph/reader assignments; all-body deterministic forward propagation, successor arc domains, fixed-crib modular linear unit propagation, shared reset/openings and AllDifferent. Fixed ascending choices, no language fit. Exact full key-set enumeration on reduced controls.',rungs=dict(K='Only common glyph naming supplied, translations unknown',C24='firstmin(24,OPEN[b])letters151total',C12='firstmin(12,OPEN[b])letters91total',R='ciphertextonly'),caps=dict(controls=120,control_rerun=600,plant=600,Rplant0=900,null=300,gate=600,Eye=600,comparisons=300,memory_bytes=6*1024**3),all_caps='CAPPED is UNKNOWN, never rejection. Both plants attempted at every rung when time allows; no first-plant stop.',source='Unchanged1065joined-prose source with36forks and18manufactured34cellcopyspans;noEye49mask imposed,no source/key redraw on outcomes.',plant_seeds=[1167100000,1167100001],null_seeds=[1167150000,1167150001],gate_seeds=list(range(1167400000,1167400004)),gate_nulls=list(range(1167450000,1167450004)),source_books=pin(R/'SOURCES1167.json'),unknown_bank_stage='At lowest rung recovering both M1plants; if none, M2unrun inladder but tested inungatedlegality.',success='>=1007/1027 plus both legalkeys reencrypt everymessage exactly, certifying all residuals as ciphertext-equivalent; matched nulls must not be readable. Uniqueplaintext requires exact.',gate='Fresh4plants+4nulls, all8outputs sealed beforeaccuracy grading; >=3/4successes, no readable null. One3/4is marginal. K cannot authorize a gate.',selector=pin(R/'ORIENTATION_SELECTOR1167.json'),count=pin(R/'COUNTGATE1167.json'),controls=pin(R/'CONTROLS1167.json'),fallback='If allM1rungswall, retain certifiedprefixhorizons; requestdraft onlywith measured forecast<=480h. Then one cheapest translationlike1071design,1920frame,KandC24 if time.',code=[pin(p) for p in sorted((ROOT/'scripts').glob('zs1167_*'))]))
 checkpoint('stage2 freeze successor-table decoder ladder and grading before fresh plants')

def spec_for(row,rung,null=False):
 # Export only information authorized by the rung, never hidden shifts/bank.
 obj=read(ROOT/row['null' if null else 'input']['path'])
 if null and obj.get('status')!='PASS':return None
 spec=dict(ciphertext=obj['ciphertext'],model=row['model'])
 if rung=='K':
  spec['supplied_naming']=read(ROOT/row['answer']['path'])['key']['reset']
  if row['model']=='M1':spec['backend']=read(R/'DECODER_FREEZE1167.json')['K_backend']
 if rung.startswith('C'):
  truth=read(ROOT/row['answer']['path']);n=int(rung[1:]);spec['crib']=[body[:min(n,OPEN[b])] for b,body in enumerate(truth['plaintext'])]
 return spec

def grade(row,o,spec):
 if o['status']!='SAT':return dict(case=row['case'],status=o['status'],correct=None,total=1027,success=False,solver=compact(o))
 o=orient(o,spec);truth=read(ROOT/row['answer']['path']);ct=read(ROOT/row['input']['path'])['ciphertext'];verify(truth['key'],truth['plaintext'],ct);verify(o['key'],o['plaintext'],ct,spec.get('crib'));correct=sum(a==b for a,b in zip(sum(truth['plaintext'],[]),sum(o['plaintext'],[])));write(G/f'outputs/graded_{row["model"]}_{row["seed"]}_{len(sum(spec.get("crib",[]),[]))}_{"K" if "supplied_naming" in spec else "U"}.json',o)
 return dict(case=row['case'],status='SAT',correct=correct,total=1027,success=correct>=1007,exact_reencryption=True,residual_equivalence_certified=True,certification='Both planted and recovered legal keys emit precisely the same complete ciphertext; all residual letters belong to its ciphertext-equivalence class.',A27_v3=o['A27_v3'],orientation_scores=o['orientation_scores'],selected_orientation=o['selected_orientation'],solver=compact(o))

def grade_null(o,spec):
 if o['status']!='SAT':return dict(status=o['status'],readable=False,tested=o.get('reason')!='Frozenparentnullconstructioncap',complete_text=False,solver=compact(o))
 z=orient(o,spec);return dict(status='SAT',tested=True,readable=any(sc['accepted_v3'] for sc,ok in zip(z['orientation_scores'],z['orientation_eligible']) if ok),complete_text=True,A27_v3=z['A27_v3'],orientation_scores=z['orientation_scores'],solver=compact(o))

def timeleft():return (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
def runrung(cases,model,rung):
 clock('ladder_rung_before',model=model,rung=rung);outs=[];nulls=[];seals=[];specs=[]
 for i,row in enumerate(cases):
  cap=900 if rung=='R' and i==0 else 600;sp=spec_for(row,rung);ns=spec_for(row,rung,True);specs.append((sp,ns))
  # Absolute stage2 deadline protects the separately authorizedEye and closeout.
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+300>7500:
   outs.append(dict(status='UNRUN_TIME_LIMIT',reason='Stage2absolute125minlimit',complete=False));nulls.append(dict(status='UNRUN_TIME_LIMIT',complete=False));continue
  o,s,r=call(sp,cap,f'ladder_{model}_{rung}_plant{i}');outs.append(o);seals.append(s)
  no,ss,rr=call(ns,300,f'ladder_{model}_{rung}_null{i}');nulls.append(no);seals.append(ss)
 write(R/f'LADDER_{model}_{rung}_OUTPUT_SEAL1167.json',dict(seals=seals,sealed_before_both_accuracy_grades=True))
 grades=[grade(row,o,sp[0]) for row,o,sp in zip(cases,outs,specs)];ng=[grade_null(o,sp[1]) for o,sp in zip(nulls,specs)];powered=len(grades)==2 and all(g['success'] for g in grades) and all(o['status']!='UNRUN_TIME_LIMIT' and g['tested'] and not g['readable'] for o,g in zip(nulls,ng))
 return dict(model=model,rung=rung,status='RECOVERED_BOTH' if powered else 'WALL',plants=grades,nulls=ng,powered=powered)

def ladder():
 clock('stage2_before');m=child('scripts/zs1167_inputs.py',['generate','ladder','M1'],120,'generate_ladder_M1');assert m['reason']=='EXIT';cases=read(R/'LADDER_INPUT_SEAL1167.json')['rows'];rows=[]
 for rung in ('K','C24','C12','R'):
  rows.append(runrung(cases,'M1',rung));write(R/'LADDER1167.json',dict(rows=rows,Lstar=dict(M1=next((x for x in ('R','C12','C24','K') if any(r['rung']==x and r['powered'] for r in rows)),None),M2=None)))
 selected=read(R/'LADDER1167.json')['Lstar']['M1']
 if selected:
  m=child('scripts/zs1167_inputs.py',['generate','ladder','M2'],120,'generate_ladder_M2');assert m['reason']=='EXIT';bcases=[r for r in read(R/'LADDER_INPUT_SEAL1167.json')['rows'] if r['model']=='M2'];rows.append(runrung(bcases,'M2',selected))
 else:write(R/'M2_LADDER_DISPOSITION1167.json',dict(status='NOT_POWERED',reason='NoM1rungrecoveredboth;M2stillreceivesStage4exactlegality.'))
 Lstar={model:next((x for x in ('R','C12','C24','K') if any(r['model']==model and r['rung']==x and r['powered'] for r in rows)),None) for model in ('M1','M2')};write(R/'LADDER1167.json',dict(rows=rows,Lstar=Lstar))
 horizons=[]
 for r in rows:
  horizons.append(dict(model=r['model'],rung=r['rung'],plants=[dict(case=p['case'],status=p['status'],certified_prefix=p.get('solver',{}).get('certified_prefix',0),seconds=p.get('solver',{}).get('seconds'),nodes=p.get('solver',{}).get('nodes')) for p in r['plants']]))
 write(R/'WALL_HORIZON1167.json',dict(rows=horizons,rule='Only independent legal-key prefix reencryption counts; assigned walk cells without a completed witness do not.',all_M1_rungs_wall=not any(r['powered'] for r in rows if r['model']=='M1')))
 write(R/'REQUEST_FORECAST1167.json',dict(status='NOT_READY',request_draft_written=False,job_submitted=False,required_upper_forecast_hours=480,reason='No measured completion of an unknown-coordinate rung supports a validated forecast within10x48hours. Branch-prefix growth is not a calibrated full-tree runtime extrapolation.',horizons=pin(R/'WALL_HORIZON1167.json')))
 if not any(r['powered'] for r in rows if r['model']=='M1'):
  remain=7500-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
  write(R/'FALLBACK_DISPOSITION1167.json',dict(status='UNRUN_TIME_LIMIT' if remain<1320 else 'READY_FOR_IMPLEMENTATION',candidate='DTRI:dihedralD83, cheapest translationlikegroupamong1071stillconditionaldesigns',new1920_interpretation='fresh1920-characterdiagnosticframing,KandC24,one design only',stage2_seconds_remaining=remain,minimum_full_caps_and_controls_seconds=1320,reason='Stage2absolute125minuteallocation;missingimplementationisnotclaimedasanexternalblocker. RequiredEyecomparisonsandcloseoutremainreserved.'))
 with (ROOT/'notes/ZSUCC_20261107.md').open('a') as f:f.write('\nStage 2: '+str([(r['model'],r['rung'],r['status'],[p['correct'] for p in r['plants']]) for r in rows])+'. L*='+str(Lstar)+'. All rung outputs sealed before grading.\n')
 clock('stage2_complete',Lstar=Lstar);checkpoint('stage2 synthetic ladder outputs seals and recovery power')
if __name__=='__main__':dict(freeze=freeze,run=ladder)[sys.argv[1]]()
