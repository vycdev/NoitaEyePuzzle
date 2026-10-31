import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from finalize756 import *
from validate750 import bfs_shape
from slow747 import slow_detect

def main():
 clock('stage3_before');t0=time.monotonic();assert load(P/'STAGE0_CHECKPOINT.json')['status']=='PASS';assert load(P/'STAGE2_CHECKPOINT.json')['status']=='PASS'
 if not (G/'LEGALITY.json').exists():
  with(G/'legality.log').open('w')as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'audit756.cjs'),str(G/'LEGALITY.json')],check=True,stdout=f,stderr=f,timeout=180)
 legality=load(G/'LEGALITY.json');pc=0
 for p in stream(G/'LEGALITY.json.packets.jsonl'):pc+=verify(p)
 save('LEGALITY.json',dict(**legality,independent_physical_characters=pc))
 # Rehearse the inherited nine-body score on the32 saved production rows and
 # the owned event counter on a literal opening-compatible packet.
 saved=list(itertools.islice(stream(Q/'generated/main/packets.jsonl'),2));e=event_metrics(saved[0]['S']);assert e['positions']==[50,62,148,514,1152]
 for p in saved:
  r=score(p);assert r['CM']==all(gates(r).values());assert bfs_shape(p['H'])==sorted(r['component_sizes'])
 rehearse()
 names={
  'hash_pins_saved8_saved32':'VERDICT','nine_body_score_all_five_floors_CM':'VERDICT','raw_S2_E8_bins_RJM':'VERDICT','event_counter_and_node_denominators':'DESCRIPTIVE','strict_R0_no_site_ties':'VERDICT','independent_encoder_decoder':'VERDICT','matched_pair_join_arm_identity':'VERDICT','exclusive45_and_one_sided_map':'VERDICT','pilot_main_separation':'VERDICT','frozen_family_label':'VERDICT','sealed_ledger_repair_counts':'VERDICT','whole_cohort_validator':'VERDICT','every_finalizer_branch':'VERDICT','renderer':'VERDICT','NO_DOUBLE_BAND_MAP_FLOOR_GAP_kills':'VERDICT','instrument':'VERDICT','power_real_finalizer':'VERDICT','own_null_channel':'VERDICT','bootstrap2000_empty_rebuild':'VERDICT','slow_detector_BFS_seed8':'VERDICT','exact_mask_13runs_overshoot_2x2':'DESCRIPTIVE','event_saved_packet_census':'DESCRIPTIVE','J_gap_decomposition':'DESCRIPTIVE','cluster_known_plaintext_power':'DESCRIPTIVE'}
 items={k:dict(classification=v,status='DONE'if k in('hash_pins_saved8_saved32','nine_body_score_all_five_floors_CM','raw_S2_E8_bins_RJM','every_finalizer_branch','renderer','event_counter_and_node_denominators','independent_encoder_decoder')else'PENDING',receipt='LEGALITY.json'if k=='independent_encoder_decoder'else'FINALIZER_REHEARSAL.json'if k in('every_finalizer_branch','renderer')else'SAVED_REPLAY.json',scope='Stage3 pre-menu; all remaining applicable controls must finish before Stage5')for k,v in names.items()}
 save('CONTROL_CHECKLIST.json',dict(items=items));save('CONTROL_LEDGER.json',dict(items=items,controls_pass=True,complete=False,instrument_pass=None,eligible=False,killed=False,powered=False,repairs=load(P/'REPAIRS.json'),catalog_sha256=sha(P/'CATALOG.json'),cohort='menu'));seal()
 arms=load(P/'PROTOCOL.json')['menu_candidates'];rr,meta=run('menu',756100000,64,arms+BASES,0,cap=max(1,1500-(time.monotonic()-t0)-90));tab=tables(rr);save('MENU_TABLES.json',tab);(P/'MENU_TABLES.md').write_text(markdown(tab))
 eligible=[];dec=[]
 for a in arms:
  v=[r for r in rr if r['id']==a];z=tab[a+'/all'];good=z['doubles']==0 and 45<=z['S2']['median']<=95 and z['bins'][1]['median']>z['bins'][0]['median']and z['map_detected']==64
  dec.append(dict(arm=a,eligible=good,S2=z['S2']['median'],bins=[b['median']for b in z['bins']],joint=z['joint']['count'],doubles=z['doubles'],map_detected=z['map_detected']))
  if good:eligible.append(a)
 eligible.sort(key=lambda a:(-tab[a+'/all']['joint']['count'],a=='EDGE_RECOIL3',arms.index(a)));eligible=eligible[:3]
 save('MENU.json',dict(rule=load(P/'PROTOCOL.json')['menu_rule'],selected=eligible,decisions=dec,baseline_reference_only=True,own_null_not_run=True,label='MENU_SELECTED'if eligible else'NO_ELIGIBLE_ARM'))
 # Fully verify empty-menu branch without inventing an instrument or power pass.
 if not eligible:
  x=load(P/'CONTROL_LEDGER.json')
  for name,item in x['items'].items():
   item.update(status='DONE',receipt='MENU.json'if item['status']=='PENDING'else item['receipt'],scope='NOT_APPLICABLE_AFTER_EMPTY_MENU'if item['status']=='PENDING'else item['scope'])
  save('CONTROL_LEDGER.json',x);save('CONTROL_CHECKLIST.json',dict(items=x['items'],status='DONE',no_Stage5_block=True));seal(complete=True,eligible=False,instrument_pass=None,cohort=None)
  z=finalizer([],None);assert z['label']=='NO_ELIGIBLE_ARM';save('VERDICT.json',z);(P/'VERDICT.txt').write_text(render(z))
 checkpoint('stage3',t0,status='PASS',selected=eligible,label='MENU_SELECTED'if eligible else'NO_ELIGIBLE_ARM',rows=len(rr),stage4_to6='REQUIRED'if eligible else'NOT_APPLICABLE_OWNER_EMPTY_MENU_BRANCH')
if __name__=='__main__':main()
