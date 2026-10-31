print('771_SOURCE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from kernel771 import *
BASES=['WHOLE_L36_B210','OVERLAP_L36_B140']
AUDIT_BOOKS=None
def freeze():
 old={s['id']:s for s in load(OLD/'SETTINGS.json')['settings']};settings=[copy.deepcopy(old[b])for b in BASES];tiles=[]
 for b in BASES:
  for k,t,h in[(6,22,1),(6,22,4),(3,22,1),(6,16,1)]:
   s=copy.deepcopy(old[b]);s.update(id='TILE_'+b+f'_K{k}_T{t}_H{h}',tile=True,k=k,t=t,h=h,B=k*t,base=b);tiles.append(s)
 settings+=tiles;save('SETTINGS.json',dict(settings=settings,tile_count=len(tiles),frozen_before_cipher=True,rule='Whole quote profiles unchanged from767; replace two-clock tie-grid with one t-letter whole-book window on public triples [0,1,2] and [6,7,8], or first triple only. Start is public fork+h+1; one pairwise unequal separator on each side. No near-copy edits.',post_hoc=['WHOLE_REP selected by owner after767 exposed frontier corners','block confinement chosen after Eye within-block share1.0','largest<=5','n5>=12','every k,t,h dial and all targets'],arithmetic='A tile of length<=22 cannot by itself make a24-character same-clock passage. Quotes are unchanged, so planned shifted passages/closures are exactly those of the base; accidental isomorphs/restarts remain possible.',source_only_bands=dict(R=[.85*363,1.15*363],J=[.85*111,1.15*111],largest=5,no_same_clock_run24=True)))
 return tiles
def source_predictions(s,rates):
 ps=plainstats(s['pt']);mm=merged(ps['H']);return dict(trial=s['trial'],law=s['law'],language=s['language'],source_hash=s['source_hash'],R=ps['R'],J=ps['J'],M=ps['M'],merged_windows_M=len(mm),windows_X=ps['passages']-len(mm),closures_m=closures(mm)['total'],largest=ps['largest'],histogram=ps['histogram'],passages=ps['passages'],closures=ps['closures'],machines={m:prediction(s['pt'],r)for m,r in rates.items()})
def audit_final(s,books=None):
 global AUDIT_BOOKS
 if books is None:
  if AUDIT_BOOKS is None:AUDIT_BOOKS={b['book']:b for b in S.books()}
  books=AUDIT_BOOKS
 source_check(s,books);p=independent_plain(s['pt']);assert p['largest']<=5
 assert .85*363<=p['R']<=1.15*363 and .85*111<=p['J']<=1.15*111,'final source R/J band'
 for i,j,f in S.TREE:
  run=0
  for t in range(f+1,min(L[i],L[j])):
   run=run+1 if s['pt'][i][t]==s['pt'][j][t]else 0;assert run<24,'source same-clock24'
 return p
def guarded_source(node,law,t,index):
 rejected=[]
 for attempt in range(128):
  s=node.call(dict(mode='source',law=law,trial=t,attempt=attempt))
  if s.get('status','ok')!='ok':return s
  s.update(index=index,w=2)
  if law=='BASELINE':source_check(s);return s
  source_check(s);p=independent_plain(s['pt']);reasons=[]
  if p['largest']>5:reasons.append('unintended_class_above5')
  if not(.85*363<=p['R']<=1.15*363 and .85*111<=p['J']<=1.15*111):reasons.append('source_R_J_band')
  for i,j,f in S.TREE:
   run=0
   for at in range(f+1,min(L[i],L[j])):
    run=run+1 if s['pt'][i][at]==s['pt'][j][at]else 0
    if run>=24:reasons.append('same_clock_run24');break
   if 'same_clock_run24'in reasons:break
  if not reasons:
   s['source_acceptance']=dict(attempt=attempt,rejected=rejected,rule='Public-text only: largest<=5, source R/J15%, no same-clock24. No cipher, key, n5 or score is consulted.');audit_final(s);return s
  rejected.append(dict(attempt=attempt,source_hash=s['source_hash'],reasons=reasons,largest=p['largest'],R=p['R'],J=p['J']))
 raise RuntimeError('SOURCE_VALIDITY_CAP128 '+law+' '+str(t))
def run():
 clock('stage3_before');native();tiles=freeze();data=load(P/'KERNEL_TABLES.json')['groups'];rates={m:data['763/'+m+'/ALL']['pooled']for m in ['K0','R_6_3']};folder=G/'source_audit';folder.mkdir(exist_ok=True)
 # Public books stay in the approved storage and are streamed/read-only.
 books={b['book']:b for b in S.books()};out={};survivors=[];pred=[]
 with Node()as node,(folder/'sources.jsonl').open('w')as sf:
  bookpins=node.call(dict(mode='books'));save('BOOK_PINS.json',dict(status='PASS',books=bookpins))
  for dial in tiles:
   vv=[];fail=None
   for ix in range(64):
    t=trial(771510000,ix);s=guarded_source(node,dial['id'],t,ix)
    if s.get('status','ok')!='ok':fail=s;break
    s.update(index=ix,w=2);ps=audit_final(s,books);sf.write(canon(s)+'\n');v=source_predictions(s,rates);pred.append(v);vv.append(v)
   if fail:out[dial['id']]=dict(status='CAPACITY_INFEASIBLE',n=len(vv),scope=fail['scope'],receipt=fail);continue
   mr=statistics.median(v['R']for v in vv);mj=statistics.median(v['J']for v in vv);legal=.85*363<=mr<=1.15*363 and .85*111<=mj<=1.15*111
   out[dial['id']]=dict(status='LEGAL'if legal else'OUT_OF_SOURCE_BAND',n=64,R=D.describe([v['R']for v in vv]),J=D.describe([v['J']for v in vv]),M=D.describe([v['M']for v in vv]),largest=D.describe([v['largest']for v in vv]),five_tie_bins=[D.describe([v['machines']['K0']['ties'][b]for v in vv])for b in range(5)],predicted_S2={m:D.describe([v['machines'][m]['S2']for v in vv])for m in rates},planned_passages=D.describe([v['passages']for v in vv]),planned_closures=D.describe([v['closures']['total']for v in vv]),new_passages_by_tile_alone=False)
   if legal:survivors.append(dial['id'])
   clock('stage3_source_progress',setting=dial['id'],sources=64)
 save('source_predictions.json',pred,G);save('SOURCE_AUDIT.json',dict(status='DONE',settings=out,surviving=survivors,separate_checks='767 donor replay; independent24-slice graph; explicit no-same-clock24; public book hashes and whole windows',all_final_sources_checked=True));save('SOURCE_PREDICTION_SEAL.json',dict(status='SEALED_BEFORE_CIPHER',sha256=sha(G/'source_predictions.json'),rows=len(pred),settings_sha256=sha(P/'SETTINGS.json'),kernel_holdout=load(P/'HOLDOUT.json')['later_predictions_report_only']));checkpoint(3,status='DONE',surviving=survivors)
