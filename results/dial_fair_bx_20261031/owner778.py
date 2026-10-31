"""Written assertion-by-assertion audit of all numerical owner readings."""
from base778 import *
def run():
 clock('owner_full_comparison_before');z=read(D/'OWNER_COUNTS_RECOUNT.json');summary=z['summary'];pairs=z['paired'];checks=[]
 def check(name,actual,stated,tol=0):checks.append(dict(name=name,actual=actual,stated=stated,tolerance=tol,agrees=abs(actual-stated)<=tol))
 for a,n in [('R63_BX',14),('K0_F1',40),('K0_W1',26),('R63_W1_BX',15),('R63_W2',18)]:check('CMm5/'+a,summary[a]['CMm5'],n)
 for a,counts in [('R63_BX',[2,12]),('K0_W1',[10,16]),('K0_F1',[14,26])]:
  for l,n in zip(['en','fi'],counts):check('CMm5/'+a+'/'+l,summary[a]['by_language'][l],n)
 def pair(a,b,event,w,l,p=None,direction='p_R',tol=.00005):
  v=pairs[a+':'+b+'/'+event+'/all'];check(a+':'+b+'/'+event+'/n10',v['n10'],w);check(a+':'+b+'/'+event+'/n01',v['n01'],l)
  if p is not None:check(a+':'+b+'/'+event+'/'+direction,v[direction],p,tol)
 pair('R63_BX','K0_F1','CMm5',14,40,.000268,'p_K',.0000005);pair('R63_BX','K0_W1','CMm5',14,26,.0403,'p_K')
 for b,w,l,p in [('K0_F1',15,12,.351),('K0_W1',15,7,.067),('R63_BX',15,4,.0096),('R63_W2',15,10,.212),('K0_BX',15,0,None)]:pair('R63_W1_BX',b,'CMm5',w,l,p,tol=.0005)
 check('W1BX report trials',summary['R63_W1_BX']['n'],2048);check('W1BX CM5F',summary['R63_W1_BX']['CM5F'],3)
 pair('R63_W1_BX','K0_F1','CM5F',3,0);pair('R63_W1_BX','K0_W1','CM5F',3,1)
 for lang,w,l in [('en',4,3),('fi',11,9)]:
  v=pairs['R63_W1_BX:K0_F1/CMm5/'+lang];check('W1BX:F1/'+lang+'/n10',v['n10'],w);check('W1BX:F1/'+lang+'/n01',v['n01'],l)
 gates=['largest_le5','M_ge12','n5_ge12','S2_band','bin1','bin2','R','J']
 vals={'R63_W1_BX':[.360,.468,.499,.351,.817,.440,.609,.658],'R63_BX':[.097,.527,.427,.896,.760,.845,.512,.393],'R63_W2':[.389,.154,.189,.908,.764,.862,.476,.400],'K0_F1':[.230,.875,.684,.277,.556,.395,.703,.855],'K0_W1':[.231,.862,.695,.602,.149,.567,.745,.865]}
 for a,vv in vals.items():
  for g,n in zip(gates,vv):check('share/'+a+'/'+g,summary[a]['gate_shares'][g],n,.0005)
 for a,f,n in [('R63_W1_BX','largest',7),('R63_BX','largest',64),('R63_W1_BX','S2',40.5),('R63_BX','S2',56)]:check('median/'+a+'/'+f,summary[a]['medians'][f],n)
 corner={'R63_W1_BX':[47,.353,389,118,18,3,13,12,20,18],'R63_BX':[54,.267,392.5,117,17,3,10.5,19,18,15.5],'R63_W2':[53,.275,373,112,18,3,12,17.5,20.5,17.5],'K0_F1':[49.5,.348,381,116,15,4.5,12,14.5,18,20],'K0_W1':[48,.349,383,116,15,5,13.5,13,19,20.5]}
 for a,nums in corner.items():
  c=summary[a]['corners'];fields=['S2','E8','R','J','passages']
  for f,n in zip(fields,nums[:5]):check('corner_median/'+a+'/'+f,c['medians'][f],n,.0005 if f=='E8'else 0)
  for k,n in enumerate(nums[5:]):check('corner_bin/'+a+'/'+str(k),c['bins'][k],n)
 for a,n in [('R63_W1_BX',9),('R63_BX',5),('R63_W2',11),('K0_F1',9),('K0_W1',6)]:check('corners_passages_ge18/'+a,summary[a]['corners']['passages_ge18'],n)
 pair('R63_W2','K0_F1','CMm5',18,18);pair('R63_W2','K0_W1','CMm5',18,8);pair('R63_W2','K0_F1','CM5F',9,0,.00195,tol=.000005);pair('R63_W2','K0_W1','CM5F',9,1)
 # The old full-n comparison contains14:40; the smaller report is paired only
 # to its actual intersection. Rates such as "ninefold" are approximate prose.
 check('BX MF relative to W2 MF',summary['R63_BX']['MF']/summary['R63_BX']['n']/(summary['R63_W2']['MF']/summary['R63_W2']['n']),9,1)
 differences=[c for c in checks if not c['agrees']];save('OWNER_COMPARISON.json',dict(checks=checks,count=len(checks),differences=differences,all_exact_or_declared_rounding_agree=not differences,item6='Provenance:775 moved the scoreboard rule after a single delayed-reader dial; no extra numeric assertion.',Eye_targets='Copied only from task and three permitted committed receipts.'))
 rebuild=read(D/'REBUILD.json')
 if differences and rebuild['label']=='REBUILD_AGREES':rebuild['label']='REBUILD_SLIP';rebuild['owner_corrections']=differences;save('REBUILD.json',rebuild)
 checkpoint('owner_full_comparison',checks=len(checks),differences=len(differences));return dict(checks=len(checks),differences=len(differences))
