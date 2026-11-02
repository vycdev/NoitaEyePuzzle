"""Direct verdict recount from saved rows; no production count/label functions."""
from common886 import *
from scipy.stats import fisher_exact
def run():
 checkpoint('verdict_rebuild_before');g={}
 for slot in [0,1]:
  for r in lines(G/f'main/part{slot}/rows.jsonl'):
   a=r['id'];g.setdefault(a,dict(n=0,LATE5=0,CMm5=0,JOINT51=0));g[a]['n']+=1
   for e in ['LATE5','CMm5','JOINT51']:g[a][e]+=int(r[e])
 def p(x,y,side='greater',event='JOINT51'):
  a,b=g[x],g[y];return float(fisher_exact([[a[event],a['n']-a[event]],[b[event],b['n']-b[event]]],alternative=side).pvalue)
 def rate(a,e):return g[a][e]/g[a]['n']
 def escape(c,t):
  a=c+'_'+t;b='REF_'+t;nu=a+'_NULL';return rate(a,'JOINT51')>=.02 and rate(a,'JOINT51')>=4*rate(b,'JOINT51')and p(a,b)<.002 and p(a,nu)<.002 and rate(a,'LATE5')>=.5*rate(b,'LATE5')
 texts=['SB3L','FSL'];AW={c:any(escape(c,t)for t in texts)for c in ['AW03','AW33']};AK={c:any(escape(c,t)for t in texts)for c in ['AK03','AK33']}
 prior=read(ROOT/'results/alphabet_guard_doors_20261102/MAINB_COMPACT.json');agree={}
 for c in AW:
  oldc={'AW03':'ALPHA_G0W3','AW33':'ALPHA_G3W3'}[c];ok=[]
  for t in texts:
   a=g[c+'_'+t];b=prior[oldc+'_'+t+'/all'];k=b['events']['JOINT51'];ok.append(float(fisher_exact([[a['JOINT51'],a['n']-a['JOINT51']],[k,b['n']-k]],alternative='two-sided').pvalue)>.002)
  agree[c]=all(ok)
 A='REBUILD_DIFFERS'if not any(AW.values())or read(D/'BYTE_COMPARISON.json')['defect_882']else'REBUILD_AGREES'if any(AW[c]and agree[c]for c in AW)else'REBUILD_MIXED'
 prices=read(D/'PRICES.json')['K'];cheap=all(q['total_bits']<=43 for q in prices.values());weak=[]
 for c in AK:
  for t in texts:
   best=max(['AW03_'+t,'AW33_'+t],key=lambda a:rate(a,'JOINT51'));a=c+'_'+t;weak.append(rate(a,'JOINT51')<.5*rate(best,'JOINT51')and p(a,best,'less')<.002)
 B='K_ENTERS'if any(AK.values())and cheap else'W_ONLY'if not any(AK.values())and any(AW.values())and all(weak)else'K_MIXED'
 complete=all(g.get(c+'_'+t,{}).get('n')==1024 and g.get(c+'_'+t+'_NULL',{}).get('n')==512 for c in ['REF','AW03','AW33','AK03','AK33']for t in texts)
 if not read(D/'POWER.json')['powered']['B']:B='UNPOWERED'
 if not complete:A=B='INCOMPLETE'
 if not(read(D/'CONTROLS.json')['passed']and read(D/'CONTROL_REPLAY.json')['passed']):A=B='FAILED_CONTROL'
 labels=dict(A=A,B=B);assert labels==read(D/'VERDICTS.json')['labels'];write(D/'VERDICT_REBUILD.json',dict(passed=True,labels=labels,AW_escape=AW,AK_escape=AK,AW_agrees=agree,groups=g));checkpoint('verdict_rebuild_complete',labels=labels)
if __name__=='__main__':run()
