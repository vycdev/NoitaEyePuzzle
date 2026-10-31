import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
import stage1_755 as S1, descriptive755 as Des, dispersion755 as Dis, power755 as Pw

def supplemental():
 clock('supplemental_validation_before');empty=G/'supplemental_empty';empty.mkdir(exist_ok=False);products={}
 def save_empty(name,z):
  p=empty/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(canon(z)+'\n');products[name]=digest(z)
 def check(name):
  assert canon(json.loads((empty/name).read_text()))==canon(json.loads((D/name).read_text())),name
 S1.save=save_empty;oldrows=S1.reliability();check('RELIABILITY.json');S1.calibrate(oldrows);check('INTERVAL_CALIBRATION.json');check('generated/calibration_tables.json')
 prs=readrows(G/'pilot_rows.jsonl');pilot=json.loads((D/'PILOT.json').read_text());cis=[variance_interval(matrix(prs,l,'E8'),seed=755930000+li) for li,l in enumerate(LANGS)];assert canon(cis)==canon(pilot['components']);save_empty('PILOT_COMPONENTS.json',cis)
 Des.save=save_empty;Des.stage5();check('DIRECT_JOINT.json');check('REALIZED_ANATOMY.json');Dis.save=save_empty;Dis.dispersion();check('DISPERSION.json')
 # Independent expression of every751 rate and exact interval, without another Eye read.
 rs=readrows(OLD/'generated/main/rows.jsonl');old=json.loads((D/'STAGE6_BITS.json').read_text());rebuilt={}
 for arm in ['K0','K0_LOW','R_6_3']:
  rebuilt[arm]={}
  for lang in ['all',*LANGS]:
   vv=[r for r in rs if r['id']==arm and not r['control'] and (lang=='all' or r['language']==lang)];rebuilt[arm][lang]={}
   for name,band,tail in [('tail',(45,95),True),('window',(45,95),False),('narrow',(56,76),False)]:
    for join in ['none','J>=90','J111+-20']:
     hits=[band[0]<=r['S2']<=band[1] and (r['E8']<=.227 if tail else .197<=r['E8']<=.257) and (True if join=='none' else r['J']>=90 if join=='J>=90' else 91<=r['J']<=131) for r in vv];r=Des.rate(hits);rebuilt[arm][lang][name+'/'+join]=r
 assert canon(rebuilt)==canon(old['rates']);save_empty('STAGE6_RATE_REBUILD.json',rebuilt)
 # Re-run frozen power reducer, finalizer, exact-key test and confidence limits into empty owned directory.
 Pw.save=save_empty;Pw.power();check('POWER.json');check('generated/power_replicates.json')
 # Every corner/late screening ranking and selection count is independently rebuilt from rows.
 screen=readrows(G/'screen_rows.jsonl');sp=readrows(G/'spikes_rows.jsonl');sel=json.loads((G/'late_selection.json').read_text());so=json.loads((G/'screen_objects.json').read_text());scr=json.loads((D/'SCREEN.json').read_text());q=scr['selected_per_language'];nk=scr['keys_per_language'];recall={}
 for l in LANGS:
  mean=matrix(screen,l,'E8').mean(0);rank=sorted(range(nk),key=lambda j:(mean[j],digest(so['keys'][l][j]['key'])));assert rank[:q]==sel[l]['selected_indices'];assert [j for j in range(nk) if j not in rank[:q]][:q]==sel[l]['control_indices'];assert [float(mean[j]) for j in rank[:q]]==sel[l]['selected_means']
  ss=json.loads((G/'spikes_objects.json').read_text());v=matrix(sp,l,'E8').mean(0);bot=sorted(range(520),key=lambda j:(v[j],digest(ss['keys'][l][j]['key'])))[:16];assert bot==scr['spike_recall'][l]['bottom16']
 save('SUPPLEMENTAL_VALIDATION.json',{'status':'DONE','empty_directory':str(empty.relative_to(ROOT)),'canonical_products':products,'calibration_all_intervals':True,'power_all_intervals_exact_tests_finalizer':True,'saved_bits_all_rates_intervals':True,'pilot_components':True,'screen_ranks_controls_spikes':True,'Eye_receipt_reread':False})
 clock('supplemental_validation_checkpoint');print('SUPPLEMENTAL_VALIDATION_DONE',flush=True)
if __name__=='__main__':supplemental()
