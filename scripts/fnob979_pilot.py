"""Serial development comparison, byte-identical972 packets and977 models."""
from fnob979_common import *
from fnob979_native import Beam
from fnob979_controls import verify
import resource
CAPS={16384:8.,131072:64.,524288:256.}
def freeze():
 assert read(R/'CONTROLS.json')['label']=='CONTROLS_PASS';checkpoint('stage2_freeze_before');search_check()
 write(R/'PILOT_FREEZE.json',dict(widths=[16384,131072,524288],caps_seconds=CAPS,call_order='All144 B16384 calls first; then all144 B131072; B524288 only72 one-x calls if measured price and memory fit remaining110machine minutes. Every new call checks cumulative pilot budget and3:15 cutoff.',caps_formula='977 base8seconds at16384; width-proportional64seconds at131072 and256seconds at524288. Retain these only if measured baseline cost and budget permit. No post-answer language/model changes.',phaseA='Exact972 crib paths first; keep every legal partial word/naming up to a fixed800000-seed memory guard. If enumeration caps, report incomplete PhaseA and do not beam-truncate or solve from partial seeds.',policy='One independent letter at a time; each state has nine heads. First earliest body-order head with named next label. Otherwise exact legal-letter existence over demanded lazy word digits; choose minimum legal-letter count, body-order ties. A named label has at most one letter for each resolved legal action assignment; still-unknown key digits may branch. Shared whole ciphertext prefixes tied under per-body-reset proof. Only legality is hard.',ranking='Sum of order4 conditional log probabilities divided by number of placed body letters, including each tied copy. Separate body contexts. Candidate ties: parent order, ascending letter,972 demanded-digit DFS. Every complete child legal before ranking. Dedup exact full plaintext, head positions, word mask/digits and global bijective naming; hash alone never identifies states. Streaming B+1 unique legal children in score order; rank B+1 can be a lower bound.',models_sha256=sha(B977/'MODELS.json'),model_files={m['path']:m['sha256']for m in read(B977/'MODELS.json')['models']},source_files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('fnob979_*'))if p.is_file()},binary_sha256=sha(G/'ordered.dylib'),historical_pins_sha256=sha(R/'PINS.json'),nulls='Both original972 structural nulls at0x; first two original972 wrong-menu cribs at1x, identical977 preselection.',one_x_lengths=OPEN,plant_count=24,pilot_machine_cap_seconds=6600,all_machine_cap_seconds=12000,maxexp=2000000000,success='At widest affordable B for each rung, BEAM_LOOSE if any structural/wrong-menu control yields full legal decode; else BEAM_0X if both0x plants recover>=98%; BEAM_1X if both1x plants only; else BEAM_WEAK. Only0x cells eligible up to3 fresh owner gates;1x route belongs976, priced unsubmitted draft only.',gate='At least3/4 fresh planted cases>=98%, residual differences certified by legal-key exact re-encryption, all messages reencrypt exactly; matched nulls no readable text. Freeze inputs/solver/model/budget before generation, seal outputs before reveal. No Eye IO before pushed eligible freeze.',scope='Development reuse of972, answers observational only and for grading, never unknown-key owner-gate credit.',seed_namespace='979xxxxxx; inherited972 plant seeds unchanged'))
 write(R/'PILOT_START.json',dict(machine_seconds=machine()));checkpoint('stage2_freeze_checkpoint')
def calls():
 menu=read(OG/'MENU.json')['alphabets']
 for rule in RULES:
  for A in [27,30]:
   plants=read(OLD/f'PILOT_{rule}_A{A}.json')['plants'];entries={e['id']:e for e in menu[str(A)]}
   for pi in range(2):
    ident=f'{rule}_A{A}_{pi}';inp=read(OG/f'inputs/{ident}.json');ans=read(OG/f'answers/{ident}.json');truth=ans['source']['plaintext'];word=[x%(12 if rule=='H2'else(3 if j<3 else 4)if rule=='H3'else 13 if rule=='B3'else 16 if rule=='L1'else A)for j,x in enumerate(ans['word'])]
    cc=[('plant','1x',inp['ciphertext'],[r[:n]for r,n in zip(truth,OPEN)]),('plant','0x',inp['ciphertext'],[[]for _ in L])]
    for j in range(2):cc.append((f'null{j}','0x',read(OG/f'inputs/{ident}_null{j}.json')['ciphertext'],[[]for _ in L]))
    for j,w in enumerate(plants[pi]['wrong'][:2]):
     ent=entries[w['menu_entry']];cc.append((f'wrong{j}','1x',inp['ciphertext'],[[]if p is None else[ALPH[A].index(c)for c in p]for p in ent['prefixes']]))
    for kind,rung,ct,crib in cc:yield dict(plant=ident,rule=rule,A=A,plant_index=pi,kind=kind,rung=rung,ct=ct,crib=crib,truth=truth,word=word,q=ans['q'])
def pilot_used():return machine()-read(R/'PILOT_START.json')['machine_seconds']
def run(width):
 f=read(R/'PILOT_FREEZE.json');beam=Beam();rows=read(R/'PILOT_ROWS.json')if(R/'PILOT_ROWS.json').exists()else[];cap=CAPS[width]
 checkpoint('stage2_width_before',B=width,cap=cap);search_check()
 for c in calls():
  if width==524288 and c['rung']!='1x':continue
  if any(r['plant']==c['plant']and r['kind']==c['kind']and r['rung']==c['rung']and r['B']==width for r in rows):continue
  search_check()
  if pilot_used()+cap+2>6600:
   write(R/f'B{width}_BUDGET_STOP.json',dict(reason='110 summed machine-minute pilot limit; next full frozen call cannot fit',used=pilot_used(),next=c['plant']+'_'+c['kind']+'_'+c['rung'],cap=cap));break
  name=f"{c['plant']}_B{width}_{c['kind']}_{c['rung']}";t=time.monotonic()
  z=beam.run(c['ct'],c['rule'],c['A'],c['crib'],width=width,cap=cap,maxexp=f['maxexp'],truth=c['truth']if c['kind']=='plant'else None,word=c['word']if c['kind']=='plant'else None,q=c['q']if c['kind']=='plant'else None)
  assert z['status']!='FAILED_CONTROL',('FAILED_CONTROL',name,z['stats'])
  path=G/f'outputs/{name}.json';write(path,z);sealed=sha(path);correct=[]
  for h in z['hits']:
   verify(h,c['ct'],c['rule'],c['A']);assert all(r[:len(p)]==p for r,p in zip(h['plaintext'],c['crib']));correct.append(sum(a==b for r,s in zip(h['plaintext'],c['truth'])for a,b in zip(r,s)))
  ranks=[i+1 for i,h in enumerate(z['hits'])if h['plaintext']==c['truth']];elapsed=time.monotonic()-t;charge('pilot_'+name,elapsed)
  rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;assert rss<3*1024**3,('RSS_CAP',rss)
  rows.append({**{k:c[k]for k in ['plant','rule','A','plant_index','kind','rung']},'B':width,'cap':cap,'status':z['status'],'full_legal':bool(z['hits']),'leaves':len(z['hits']),'selected_correct':correct[0]if correct else None,'best_correct':max(correct)if correct else None,'truth_rank':ranks[0]if ranks else None,'seconds':z['seconds'],'charged_seconds':elapsed,'maxrss_bytes':rss,'stats':z['stats'],'output_sha256':sealed,'all_leaf_reencryptions':True})
  write(R/'PILOT_ROWS.json',rows)
  checkpoint('stage2_call_checkpoint',name=name,status=z['status'],phaseA_complete=z['stats']['phaseA_complete'],phaseA_seeds=z['stats']['phaseA_seeds'],truth_departure=z['stats']['truth_text_exit_position']if z['stats']['truth_text_exit_wave']else None,pilot_machine_seconds=pilot_used(),calls=len(rows))
 summarize();checkpoint('stage2_width_checkpoint',B=width,calls=len(rows),pilot_machine_seconds=pilot_used())
def summarize():
 rows=read(R/'PILOT_ROWS.json');cells=[];old={(r['plant'],r['rung']):r for r in read(B977/'TRUTH_DEPARTURES.json')['rows']if r['B']==16384};departure=[]
 for r in rows:
  if r['kind']=='plant':
   s=r['stats'];departure.append(dict(plant=r['plant'],rule=r['rule'],A=r['A'],B=r['B'],rung=r['rung'],status=r['status'],phaseA_complete=s['phaseA_complete'],phaseA_seeds=s['phaseA_seeds'],ordered_text_departure=dict(wave=s['truth_text_exit_wave'],body=s['truth_text_exit_body'],position=s['truth_text_exit_position'],new_label=bool(s['truth_text_exit_new_label']),rank_lower_bound=s['truth_text_candidate_rank'])if s['truth_text_exit_wave']else None,old977_text_departure=old[(r['plant'],r['rung'])]['text_path'],seconds=r['seconds'],characters_correct=r['selected_correct'],truth_leaf_rank=r['truth_rank']))
 for rule in RULES:
  for A in [27,30]:
   rs=[r for r in rows if r['rule']==rule and r['A']==A];widths={g:max([r['B']for r in rs if r['rung']==g],default=0)for g in ['0x','1x']};selected=[r for r in rs if r['B']==widths[r['rung']]];counts={g:sum(r['selected_correct']is not None and r['selected_correct']*100>=98*1027 for r in selected if r['kind']=='plant'and r['rung']==g)for g in ['0x','1x']};bad=[r for r in selected if r['kind']!='plant'and r['leaves']];complete={g:len([r for r in selected if r['rung']==g])==6 for g in ['0x','1x']};label='BEAM_LOOSE'if bad else'BEAM_0X'if counts['0x']==2 and complete['0x']else'BEAM_1X'if counts['1x']==2 and complete['1x']else'BEAM_WEAK'
   cells.append(dict(rule=rule,A=A,label=label,widths=widths,caps={g:CAPS[b]if b else None for g,b in widths.items()},plants_98=counts,full_legal_controls=len(bad),complete_call_sets=complete))
 write(R/'TRUTH_DEPARTURES.json',dict(indices='body/position0-based; wave1-based; null departure means censored by cap or still retained, never assumed lost.',rows=departure));write(R/'CELL_TABLE.json',dict(cells=cells,total_calls=len(rows),pilot_machine_seconds=pilot_used(),full_legal_calls=sum(r['full_legal']for r in rows),full_legal_leaves=sum(r['leaves']for r in rows),gate_cells=[c for c in cells if c['label']=='BEAM_0X'],one_x_draft_cells=[c for c in cells if c['label']=='BEAM_1X'],stop_main_line=all(c['label']=='BEAM_WEAK'for c in cells)))
def price():
 rows=read(R/'PILOT_ROWS.json');done={r['B']for r in rows};width=131072 if 131072 not in done else 524288
 prev=16384 if width==131072 else 131072;rs=[r for r in rows if r['B']==prev and(width!=524288 or r['rung']=='1x')];ratio=width/prev;price=sum(r['charged_seconds']for r in rs)*ratio;remaining=6600-pilot_used();rss=max((r['maxrss_bytes']for r in rows),default=0)
 # Upper planning estimate includes both frontiers, choices and hash tables;
 # malloc growth and initial phaseA seeds are covered separately.
 memory=1152*(2*(1<<(width+1).bit_length())+1048576)+16*width*30+256*width+128*1024**2
 out=dict(next_width=width,previous_width=prev,previous_calls=len(rs),linear_machine_seconds=price,remaining_pilot_seconds=remaining,prior_peak_rss=rss,conservative_resident_bound_bytes=memory,memory_limit_bytes=3*1024**3,cap=CAPS[width],affordable=price<=remaining and memory<3*1024**3,rule='Measured linear work extrapolation, not sufficient-width estimate; no call starts unless full frozen cap fits remaining budget.')
 write(R/f'WIDTH_PRICE_{width}.json',out);print(canon(out))
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='price':price()
 else:run(int(sys.argv[1]))
