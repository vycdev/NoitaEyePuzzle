"""Frozen 24-plant language beam pilot; no Eye reader."""
from fnb977_common import *
from fnb977_native import Beam
from fnb977_controls import verify
WIDTHS=[1024,16384];CAP=8.;MAXEXP=20000000

def freeze():
 assert read(R/'CONTROLS.json')['label']=='CONTROLS_PASS'
 checkpoint('stage2_freeze_before');search_check()
 files=sorted((ROOT/'scripts').glob('fnb977_*'))
 write(R/'PILOT_FREEZE.json',dict(widths=WIDTHS,per_call_seconds=CAP,max_expansions=MAXEXP,pilot_machine_cap_seconds=3000,calls=288,plants=24,cribs=['1x','0x'],prefix_lengths_1x=OPEN,selection='Highest cumulative interpolated order4 log probability, separate context per body; no language floor. Language-score ties: current parent order, ascending letter,972 lazy action-digit DFS. Only complete legal children enter a beam. Stop after B+1 unique legal children because later candidate scores cannot be higher. State signature includes full prefix, partial word mask/digits and bijective naming. No guessed future text or true-key information affects ranking.',nulls='Both original972 structure-preserving nulls/plant at0x; first two original972 wrong-menu entries/plant at1x; no solver-outcome selection.',diagnostics='Synthetic answers supply observational truth flags only; they do not affect score, comparison, legality or selection. A truth rankB+1 after streaming truncation is a certified lower bound, not an exact rank of unvisited branches. Oracle legality controls additionally force true word; production never does.',models_sha256=sha(R/'MODELS.json'),source_files={str(p.relative_to(ROOT)):sha(p)for p in files},binary_sha256=sha(G/'beam.dylib'),historical_pins_sha256=sha(R/'PINS.json'),gate_rule='Only BEAM_0X cells may enter up to3 fresh four-plant/four-null owner gates. At least3/4 >=98%, every remaining difference ciphertext-equivalent under legal alternative key, exact re-encryption, and no readable null text. BEAM_1X-only gets priced unsubmitted draft. Every BEAM_WEAK stops main line.',cell_labels='At widest affordable width: BEAM_LOOSE if any null/wrong crib produces a full legal decode; otherwise BEAM_0X if both0x plants >=98%; BEAM_1X if both1x plants>=98% only; BEAM_WEAK otherwise.',seed_namespace='977xxxxxx; reused972 plants retain their historical seeds. No fresh plants or random controls before eligible gate.'))
 checkpoint('stage2_freeze_checkpoint')

def run():
 f=read(R/'PILOT_FREEZE.json');beam=Beam();menu=read(OG/'MENU.json')['alphabets'];rows=[];startmachine=machine()
 checkpoint('stage2_pilot_before');search_check()
 for rule in RULES:
  for A in [27,30]:
   plants=read(OLD/f'PILOT_{rule}_A{A}.json')['plants']
   entries={e['id']:e for e in menu[str(A)]}
   for pi in range(2):
    ident=f'{rule}_A{A}_{pi}';inp=read(OG/f'inputs/{ident}.json');ans=read(OG/f'answers/{ident}.json');truth=ans['source']['plaintext']
    word=[x%(12 if rule=='H2'else(3 if j<3 else 4)if rule=='H3'else 13 if rule=='B3'else 16 if rule=='L1'else A)for j,x in enumerate(ans['word'])]
    calls=[('plant','1x',inp['ciphertext'],[r[:n]for r,n in zip(truth,OPEN)]),('plant','0x',inp['ciphertext'],[[]for _ in L])]
    for j in range(2):calls.append((f'null{j}','0x',read(OG/f'inputs/{ident}_null{j}.json')['ciphertext'],[[]for _ in L]))
    for j,w in enumerate(plants[pi]['wrong'][:2]):
     entry=entries[w['menu_entry']];crib=[[]if p is None else[ALPH[A].index(c)for c in p]for p in entry['prefixes']];calls.append((f'wrong{j}','1x',inp['ciphertext'],crib))
    for width in f['widths']:
     for kind,rung,ct,crib in calls:
      search_check();assert machine()-startmachine<3000-CAP-2,'50-minute pilot budget'
      name=f'{ident}_B{width}_{kind}_{rung}';t=time.monotonic()
      z=beam.run(ct,rule,A,crib,width=width,cap=f['per_call_seconds'],maxexp=f['max_expansions'],truth=truth if kind=='plant'else None,word=word if kind=='plant'else None,q=ans['q']if kind=='plant'else None)
      # Seal each selected output before grading; this is a reused development
      # suite, not an experimenter-blind owner gate.
      path=G/f'outputs/{name}.json';write(path,z);sealed=sha(path);correct=[];allreplay=True
      for h in z['hits']:
       verify(h,ct,rule,A);assert all(r[:len(p)]==p for r,p in zip(h['plaintext'],crib))
       correct.append(sum(a==b for r,s in zip(h['plaintext'],truth)for a,b in zip(r,s)))
      ranks=[i+1 for i,h in enumerate(z['hits'])if h['plaintext']==truth]
      elapsed=time.monotonic()-t;charge('pilot_'+name,elapsed)
      row=dict(plant=ident,rule=rule,A=A,plant_index=pi,B=width,kind=kind,rung=rung,status=z['status'],full_legal=bool(z['hits']),leaves=len(z['hits']),selected_correct=correct[0]if correct else None,best_correct=max(correct)if correct else None,truth_rank=ranks[0]if ranks else None,seconds=z['seconds'],charged_seconds=elapsed,stats=z['stats'],output_sha256=sealed,all_leaf_reencryptions=True)
      rows.append(row);write(R/'PILOT_ROWS.json',rows)
     checkpoint('stage2_plant_width_checkpoint',plant=ident,B=width,calls=len(rows),leaves=sum(r['leaves']for r in rows),pilot_machine_seconds=machine()-startmachine)
   checkpoint('stage2_cell_checkpoint',rule=rule,A=A)
 cells=[]
 for rule in RULES:
  for A in [27,30]:
   rs=[r for r in rows if r['rule']==rule and r['A']==A and r['B']==max(f['widths'])]
   null=[r for r in rs if r['kind'].startswith('null')];wrong=[r for r in rs if r['kind'].startswith('wrong')]
   good={rung:sum(r['selected_correct']is not None and r['selected_correct']>=math.ceil(.98*1027)for r in rs if r['kind']=='plant'and r['rung']==rung)for rung in ['0x','1x']}
   label='BEAM_LOOSE'if any(r['full_legal']for r in null+wrong)else'BEAM_0X'if good['0x']==2 else'BEAM_1X'if good['1x']==2 else'BEAM_WEAK'
   cells.append(dict(rule=rule,A=A,B=max(f['widths']),cap=CAP,label=label,plants_98=good,null_legal=sum(r['full_legal']for r in null),wrong_legal=sum(r['full_legal']for r in wrong),truth=[dict(plant=r['plant'],rung=r['rung'],status=r['status'],correct=r['selected_correct'],stats=r['stats'])for r in rs if r['kind']=='plant']))
 write(R/'CELL_TABLE.json',dict(cells=cells,total_calls=len(rows),pilot_machine_seconds=machine()-startmachine,full_legal_calls=sum(r['full_legal']for r in rows),full_legal_leaves=sum(r['leaves']for r in rows),model_gate='STOP_MAIN_LINE'if all(c['label']=='BEAM_WEAK'for c in cells)else'CONDITIONAL_NEXT_STAGE',gate_cells=[c for c in cells if c['label']=='BEAM_0X'],one_x_draft_cells=[c for c in cells if c['label']=='BEAM_1X']))
 checkpoint('stage2_pilot_checkpoint',calls=len(rows),labels={label:sum(c['label']==label for c in cells)for label in ['BEAM_0X','BEAM_1X','BEAM_LOOSE','BEAM_WEAK']})
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:run()
