from common875 import *
from counter875 import *
from law875 import generate,SETTINGS,structural_null
import census875 as CS
from scipy.stats import binomtest
import statistics
OLD=ROOT/'results/grammar_map_20261102'
def stream(p):
 with Path(p).open() as f:
  for l in f:yield json.loads(l)
def paired(a,b,event='MAPW'):
 assert len(a)==len(b)
 w=sum(x[event] and not y[event] for x,y in zip(a,b));l=sum(y[event] and not x[event] for x,y in zip(a,b))
 return dict(wins=w,losses=l,p=float(binomtest(w,w+l,.5,alternative='greater').pvalue) if w+l else 1)
def summary(rows):
 return dict(n=len(rows),**{k:sum(r[k] for r in rows) for k in ['MAPW','NO_CONF','NO_RJ','CORE']},mean_ties=[statistics.mean(r['tie_bins'][j] for r in rows) for j in range(5)] if rows and 'tie_bins' in rows[0] else None)
def reject(proposals,rejected):
 r=rejected/proposals
 return dict(proposals=proposals,rejected=rejected,rate=r,price_bits=-math.log2(1-r),old_NO_TEXT=r>.02,eligible=r<=.5)
def recount():
 clock('stage1_old_before');start=time.monotonic();z={};choices={};checked=0
 for spec in [dict(id=x,law=x) for x in ['PROSE','RECORD_LEMMA_FIELDS','CIRCULATION_URN']]+SETTINGS['C1']+SETTINGS['G3L']:
  ident=spec['id'];rows=[]
  for r in stream(OLD/'generated/census'/(ident+'.jsonl')):
   s=shape(r['windows']);assert all(s[k]==r[k] for k in s),(ident,r['index'],s,r)
   rows.append(decorate(dict(r)));checked+=1
  z[ident]={part:summary([r for r in rows if r['half']==part and r['setting']==ident]) for part in ['selection','confirmation']}
  null=[r for r in rows if r['setting'].endswith('_STRUCTURAL_NULL') and r['half']=='confirmation']
  if null:z[ident]['null_confirmation']=summary(null)
  z[ident]['rejection']=dict(read(OLD/'CENSUS_COUNTS.json')[ident]);rr=z[ident]['rejection'];rr['price_bits']=-math.log2(1-rr['rejection_rate'])
 for law in ['C1','G3L']:
  ids=sorted(s['id'] for s in SETTINGS[law]);choices[law]=max(ids,key=lambda x:(z[x]['selection']['MAPW'],-ids.index(x)))
 claims={'C1_2_5_0':186,'G3L_2_5_1':142};disagreements={k:[v,z[k]['confirmation']['MAPW']] for k,v in claims.items() if z[k]['confirmation']['MAPW']!=v}
 core_claims={'C1_2_5_0':407,'G3L_2_5_1':402,'RECORD_LEMMA_FIELDS':292,'CIRCULATION_URN':125}
 for k,v in core_claims.items():
  if z[k]['confirmation']['CORE']!=v:disagreements[k+'_CORE']=[v,z[k]['confirmation']['CORE']]
 for k,v in [('C1_2_5_0',60),('G3L_2_5_1',59)]:
  if z[k]['null_confirmation']['CORE']!=v:disagreements[k+'_NULL_CORE']=[v,z[k]['null_confirmation']['CORE']]
 write(D/'OLD_RECOUNT.json',dict(settings=z,selected=choices,rows_checked=checked,planner_disagreements=disagreements));write(D/'FRAMES.json',choices)
 checkpoint('old_recount_complete',seconds=time.monotonic()-start,selected=choices,disagreements=disagreements)
 return choices
def fresh(choices):
 clock('stage1_fresh_before');start=time.monotonic();folder=G/'stage1';folder.mkdir();allrows=[];prices={};specs=[dict(id='PROSE',law='PROSE')]+[next(s for s in SETTINGS[l] if s['id']==choices[l]) for l in choices]
 with (folder/'sources.jsonl').open('w') as sf,(folder/'rows.jsonl').open('w') as rf:
  for ordinal,spec in enumerate(specs):
   proposals=rejected=0
   for index in range(2048):
    attempt=0
    while True:
     assert time.monotonic()-start<1800
     trial=875100000+ordinal*10000000+index*1000+attempt;attempt+=1;proposals+=1;s=generate(spec,trial,index)
     if not s['rejected']:break
     rejected+=1
    r=decorate(CS.measure(s['pt']),s['pt']);r.update(setting=spec['id'],law=spec['law'],index=index,half='fresh_confirmation',language=s['language'],book=s['book'],trial=trial)
    sf.write(canon(s)+'\n');rf.write(canon(r)+'\n');allrows.append(r)
    if spec['law']!='PROSE':
     nn=structural_null(s,trial);nr=decorate(CS.measure(nn['pt']),nn['pt']);nr.update({k:r[k] for k in ['index','half','language','book','trial','law']});nr['setting']=spec['id']+'_NULL';rf.write(canon(nr)+'\n');allrows.append(nr)
    if index<16:
     ss=shape(CS.literal_windows(s['pt'],True));assert all(ss[k]==r[k] for k in ss);assert r['tie_bins']==tie_bins_independent(s['pt'])
   prices[spec['id']]=reject(proposals,rejected);print(canon(dict(stage='stage1',setting=spec['id'],seconds=time.monotonic()-start)),flush=True)
 out={a:summary([r for r in allrows if r['setting']==a]) for a in sorted({r['setting'] for r in allrows})}
 for law,ident in choices.items():
  a=[r for r in allrows if r['setting']==ident];b=[r for r in allrows if r['setting']==ident+'_NULL'];p=[r for r in allrows if r['setting']=='PROSE'];out[ident]['vs_null']=paired(a,b);out[ident]['vs_prose']=paired(a,p);out[ident]['rejection']=prices[ident];out[ident]['map_part']=prices[ident]['eligible'] and out[ident]['MAPW']/2048>=.1 and out[ident]['vs_null']['p']<.002 and out[ident]['vs_prose']['p']<.002
 write(D/'FRESH_MAP.json',dict(groups=out,prices=prices));checkpoint('stage1_complete',seconds=time.monotonic()-start,groups=out)
if __name__=='__main__':fresh(recount())
