import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common758 import *
def main():
 t=time.monotonic();clock('stage0_before')
 save('START.json',dict(utc=START.isoformat(),cap_seconds=10800,delivery_reserve=1500,workers_max=2,namespace=758000000,python=PY,bootstrap=str(BOOT.relative_to(ROOT)),clock='UTC elapsed conservatively charged on nonsleeping Mac'))
 paths=[M/'common756.py',M/'stage1_756.py',M/'machines756.cjs',M/'source756.py',Q/'site752.py',Q/'place752.py',O/'geometry750.py',O/'source750.py',O/'worker750.cjs',ROOT/'results/eye_map_source_20261030/source747.py',ROOT/'results/eye_map_source_20261030/physical747.py',BOOT,O/'SITES.json',ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json']
 save('AUTHENTICATION.json',dict(pins=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in paths],imported_unedited=True,no_raw_Eye=True,forbidden_steps=[753,757]))
 eye=V.event_metrics(sites=load(O/'SITES.json')['surviving']);assert(eye['cluster_returns'],eye['returns'])==(30,73)
 old=load(M/'CLUSTERS.json')['rows'];wanted={(r['group'],r['trial']):r for g in('prose','R0')for r in[r for r in old if r['group']==g][:4]};checked=[]
 for group,path,accept in [('prose',ROOT/'results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl',lambda p:p['id']=='K0'),('R0',O/'generated/main/packets.jsonl',lambda p:p['id']=='R0__K0')]:
  for p in stream(path):
   if p['control']or not accept(p)or(group,p['trial'])not in wanted:continue
   a=cluster_split(p);b=event_summary(p);r=wanted[group,p['trial']]
   for k in a:assert a[k]==r[k],(k,a[k],r[k])
   assert b['cluster_share']==a['cluster_share'];assert b['true_returns']==a['true_returns'];checked.append(dict(group=group,trial=p['trial'],hash=objsha(a)))
   if sum(x['group']==group for x in checked)==4:break
 save('SAVED_REPLAY.json',dict(status='PASS',cluster_rows=checked,exposed_old_Eye=dict(cluster_returns=30,returns=73,share=30/73),new_Eye_features_computed=False))
 save('REPAIRS.json',dict(preblock_no_value=[],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]))
 save('PROTOCOL.json',dict(features=FEATURES,matching='Machine-specific intersection count bands, selected using saved Stage1 rows only; count never enters model.',fresh='256 blocks/cell at most, EN/FI paired by trial; FRAME strictR0 vs BIN/SHIFT w0; K0/R_6_3 strictR0 vs BIN/SHIFT w1',fit='Standardized L2 logistic event loss, intercept unpenalized; inner3 whole-trial folds on outer training halves choose lambda in .001,.01,.1,1 by log loss. Equal block weights.',split='All cells of a trial together: outer fold=(trial//9)%2. Half each non-SITES cell training. Inner fold=(trial//18)%3.',gate='Matched heldout t<=.35 vs t>=.60 AUC>=.80, abs median error<=.10, other-machine heldout residual interval coverage>=.85. Leave out each machine and placement family; FRAME and K0 mandatory; any applicable failure STAT_WEAK.',conformal='Signed equal-tail split conformal residuals from other-machine calibration blocks; finite-sample order statistics; clip [0,1]; widest held-out fit interval binds. Subgroup intervals conservatively reuse whole-block residuals, not subgroup-validated.',labels=LABELS,posthoc=['Owner-specified features, bands, thresholds and hypotheses after earlier Eye exposure','Exposed 30/73, lag bins, pair counts, five forced-equality sites; no new Eye feature value before seal'],success_scope='Synthetic conditional calibration; no plaintext recovery, key bits or scoreboard change except frozen lead rule.',stage_limits_seconds=[1200,1500,2100,2400,900,900]))
 checkpoint('stage0',t,status='PASS',old_rows_replayed=8,old_eye='30/73')
if __name__=='__main__':main()
