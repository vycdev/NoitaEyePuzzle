print('772_SOURCE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import reduce772 as V
def predicted(arm):
 machine,w,back,short,mode=SPECS[arm];delay=3 if machine in['R_6_3','TWIN41_R6C3']else 2 if machine=='RECOIL2'else 0;wins=[]
 for i,j,d,s,e in WINDOWS:
  pad=back if not short or(i,j,d,s,e)in SHORT else 0;start=s-pad+delay
  if e-start>=24:wins.append((i,j,d,start,e))
 u=R.UF()
 for i,j,d,s,e in wins:
  for t in range(s,e):u.union(OFF[i]+t,OFF[j]+t+d)
 ss=[len(g)for g in u.components()if len(g)>1]
 return dict(delay=delay,back=back,R=sum(ss),J=len(ss),graph_M=sum(ss)-len(ss),passages_merged_skeleton=len(wins),merged_windows=len(wins),closures_m=V.cycles(wins),original_18_windows='overlapping relabellings can split into additional passages; arithmetic cannot predict accidental early holds, richness or the detector preceding-clock filter',detected_prediction='conditional skeleton after guaranteed settling, not an exact random-output count')
def run():
 clock('stage2_before');native();arms=['R63_B3','K0_B3',*REPORT];save('SOURCE_PREDICTIONS.json',dict(before_any_draw=True,cells={a:predicted(a)for a in SPECS},prediction_scope='guaranteed-context equalities and one edge per merged interval; before source or ciphertext draws'))
 cache={};out={};fails={};start=time.monotonic()
 with(G/'source_audit.jsonl').open('w')as fp:
  for a in arms:
   _,w,d,sh,mode=SPECS[a];diags=[]
   try:
    for i in range(64):
     tag=(w,d,sh,mode,i)
     if tag not in cache:
      s=source(772020000+i,i,a);separate_source(s);cache[tag]=s;fp.write(canon(s)+'\n')
     s=cache[tag]
     with map_context(d,sh):diag=S.diagnostics(s)
     p=plan(w,d,sh,mode);diags.append(dict(index=i,language=s['language'],book=s['book'],order3=diag['order3_loglik_per_char'],source_hash=s['source_hash']))
    out[a]=dict(status='PASS',n=64,realized=p['realized'],wanted=p['wanted'],tie_bins=F.bins_from_ids(p['ids']),largest_source=max(map(len,p['groups'])),class_histogram=p['class_histogram'],order3={lang:describe([v['order3']for v in diags if v['language']==lang])for lang in['en','fi']},separate_hard_and_BACK_checks=True)
   except(AssertionError,ValueError)as e:
    out[a]=dict(status='NOT_RUN',reason='source audit failed '+repr(e));fails[a]=repr(e)
   clock('stage2_cell',cell=a,status=out[a]['status'],elapsed=time.monotonic()-start)
  base=[]
  for i in range(64):
   s=source(772020000+i,i,'R63_W2');separate_source(s)
   with map_context():base.append(dict(language=s['language'],order3=S.diagnostics(s)['order3_loglik_per_char']))
 out['unchanged_W2']=dict(n=64,order3={lang:describe([v['order3']for v in base if v['language']==lang])for lang in['en','fi']})
 save('SOURCE_AUDIT.json',dict(cells=out,failed=fails,unique_sources=len(cache),separately_checked=True));s=state();s['source_failed']='R63_B3'in fails;seal(s);checkpoint('stage2',failed=fails)
if __name__=='__main__':globals()[sys.argv[1]]()
