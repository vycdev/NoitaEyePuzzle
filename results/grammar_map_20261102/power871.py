"""Whole-rule plug-in forecasts; no arbitrary-boundary power claim."""
from common871 import *
from decision871 import verdict
from scipy.stats import binom,beta
import numpy as np
def p_one(w,l):return float(binom.sf(w-1,w+l,.5))if w+l else 1.
def pairdraw(rng,n,k1,k2,w,l,den):
 both=k1-w;none=den-both-w-l;v=rng.multinomial(n,np.array([none,both,w,l])/den);return int(v[1]+v[2]),int(v[1]+v[3]),p_one(int(v[2]),int(v[3]))
def run():
 clock('power_before');ce=read(D/'CENSUS.json');selected=read(D/'SELECTION.json');pilot=read(D/'PILOT.json');rows=[json.loads(s)for s in(G/'pilot'/'rows.jsonl').open()];rng=np.random.default_rng(seed('whole-rule-power'));nrep=1000;out={}
 # Preserve per-index joint CMm5/LATE5, across both laws/machines and anchors.
 cells=[l+'__'+m for l in ['C1','G3L','SB3L']for m in ['I_ARC','K0P']];fields=['CMm5','LATE5'];matrix=np.zeros((128,20),np.int64)
 for j,cell in enumerate(cells):
  for r in rows:
   if r['cell']==cell:matrix[r['index'],2*j:2*j+2]=[r[f]for f in fields]
 for j,cell in enumerate(cells[:4]):
  for r in rows:
   if r['cell']==cell+'_NULL':matrix[r['index'],12+2*j:14+2*j]=[r[f]for f in fields]
 attempts=read(D/'CENSUS_COUNTS.json');lawids=[a for a in ce if a.startswith(('C1_','G3L_'))]
 for alternative in ['PILOT_PLUGIN','GRAMMAR_JOINS','MAP_ONLY','GRAMMAR_CANNOT','GRAMMAR_MIXED']:
  labels=collections.Counter()
  for rep in range(nrep):
   cc={};mp={}
   for a in lawids:
    orig=ce[a];p=orig['confirmation']['events']['MAPX']['rate'];no_text=orig['NO_TEXT']
    if alternative!='PILOT_PLUGIN':
     p=.001 if alternative=='GRAMMAR_CANNOT'else .03
     if a in selected.values()and alternative in ['GRAMMAR_JOINS','MAP_ONLY']:p=.20
     no_text=False
    else:
     q=attempts[a];no_text=rng.binomial(q['proposals'],q['rejection_rate'])/q['proposals']>.02
    k=int(rng.binomial(1024,p));rate=k/1024;map_part=False
    if a in selected.values():
     if alternative=='PILOT_PLUGIN':
      z=orig['confirmation']['events']['MAPX'];nu=orig['structural_null']['events']['MAPX'];pr=ce['PROSE']['confirmation']['events']['MAPX'];pn=orig['vs_null'];pp=orig['vs_prose']
      ka,kn,pnull=pairdraw(rng,1024,z['k'],nu['k'],pn['wins'],pn['losses'],1024)
      kb,kp,pprose=pairdraw(rng,1024,z['k'],pr['k'],pp['wins'],pp['losses'],1024);k=ka;rate=k/1024
     else:
      kn=int(rng.binomial(1024,.005));kp=int(rng.binomial(1024,.001));pnull=p_one(k,kn);pprose=p_one(k,kp)
     map_part=not no_text and rate>=.10 and pnull<.002 and pprose<.002
    cc[a]=dict(NO_TEXT=bool(no_text),confirmation=dict(events=dict(MAPX=dict(rate=rate))),map_part=map_part)
   if alternative=='PILOT_PLUGIN':
    w=rng.multinomial(1024,np.full(128,1/128));counts=w@matrix
    wn=rng.multinomial(512,np.full(128,1/128));nc=wn@matrix
   else:
    counts=np.zeros(20,np.int64);nc=np.zeros(20,np.int64)
    for j,cell in enumerate(cells):
     if cell.startswith('SB3L')or alternative=='GRAMMAR_JOINS':
      anchor=pilot['groups']['SB3L__'+cell.split('__')[1]]
      for f,field in enumerate(fields):counts[2*j+f]=rng.binomial(1024,max(.01,anchor['events'][field]['rate']))
    # Explicit alt nulls are zero; source-only alternatives have zero machine.
    for j in range(4):
     for f in range(2):nc[2*j+f]=rng.binomial(512,counts[2*j+f]/1024)
   for li,law in enumerate(['C1','G3L']):
    indices=[2*li,2*li+1];best=max(indices,key=lambda j:(counts[2*j],counts[2*j+1],cells[j]))
    j=best;m=cells[j].split('__')[1];anchor=4+(m=='K0P');ratios=[]
    for f in range(2):ratios.append(counts[2*j+f]/counts[2*anchor+f]if counts[2*anchor+f]else None)
    if alternative=='PILOT_PLUGIN':
     # Exact paired sign p from the joint parent/null row bootstrap.
     parent=matrix[:,2*j+1];null=matrix[:,12+2*j+1];w=int(wn@((parent==1)&(null==0)));l=int(wn@((parent==0)&(null==1)));pv=p_one(w,l)
    else:pv=p_one(int(nc[2*j+1]),0)
    mp[cells[j]]=dict(machine_part=all(x is not None and x>=.5 for x in ratios)and pv<.002)
   label=verdict(cc,mp,selected,dict(complete=True,powered=True));labels[label]+=1
  mode=labels.most_common(1)[0][0];target=mode if alternative=='PILOT_PLUGIN'else alternative;success=labels[target];low=float(beta.ppf(.025,success,nrep-success+1))if success else 0.
  out[alternative]=dict(labels=dict(labels),target=target,power=success/nrep,exact95=[low,float(beta.ppf(.975,success+1,nrep-success))if success<nrep else 1.],passes=low>=.80)
 passed=all(a['passes']for a in out.values())
 write(D/'POWER.json',dict(pass_=passed,**{'pass':passed},replicates=nrep,planned=dict(main=1024,null=512),alternatives=out,qualification='Plug-in estimates conditional on pilot and completed census. Joint machine indicators preserved; source-vs-prose and source-vs-null forecasts share an estimated marginal but use separate paired draws. No uniform guarantee at .10/.01/.02 or half-anchor boundaries; finite24-setting result only.',pilot_anchor_check=read(D/'PILOT_ANCHOR_CHECK.json')['pass_']))
 checkpoint('power_complete',powered=passed,label=out['PILOT_PLUGIN']['target'])
 if not passed:write(D/'FINAL_LABEL.json',dict(label='UNPOWERED',reason='Whole-rule lower95 forecast below.80; main not run'))
if __name__=='__main__':run()
