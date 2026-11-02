"""Rebuild all decisions from saved packet rows, independent of stats900."""
from runtime900 import *
from bisect import bisect_left,bisect_right
def density(x,train,h):
 v=np.asarray(train,float);answer=[]
 for value in x:
  e=-.5*((value-v)/h)**2;m=float(max(e));answer.append(m+math.log(float(np.exp(e-m).sum()))-math.log(len(v)*h*math.sqrt(2*math.pi)))
 return np.asarray(answer)
def rankauc(a,b):
 a=sorted(a);return sum(bisect_left(a,x)+.5*(bisect_right(a,x)-bisect_left(a,x))for x in b)/(len(a)*len(b))
def table(rs,neg,pos,text):
 out={}
 for j in range(16):
  train=[[r['features'][j]for r in rs if r['machine']==m and r['split']=='train'and r['text']==text]for m in (neg,pos)]
  test=[[r['features'][j]for r in rs if r['machine']==m and r['split']=='test'and r['text']==text]for m in (neg,pos)]
  sd=statistics.pstdev(train[0]+train[1]);h=max(.05*sd,1.06*sd*512**(-.2),1e-6)
  scores=[(density(z,train[1],h)-density(z,train[0],h))/math.log(2)for z in test];au=float(rankauc(*scores));p0=float(sum(v<=-2 for v in scores[0])/256);p1=float(sum(v>=2 for v in scores[1])/256)
  out[f'O{j+1:02}']=dict(AUC=au,power_negative=p0,power_positive=p1,passes=bool(au>=.75 and min(p0,p1)>=.6))
 return out
def run():
 checkpoint('label_rebuild_before');fr=read(D/'FREEZE.json');control=read(D/'CONTROLS.json');pilot=read(D/'PILOT.json');rs={stage:list(itertools.chain.from_iterable(rows(G/stage/(t+'.jsonl'))for t in ('SB3L','FSL')))for stage in ('controls','pilot')};pairs={'KW':('W_N1','K_N1'),'KW_DOOR':('AW03_A22','AK03_A22'),'SMALL':('I_ARC','B2'),'REPORT':('I_ARC','K0P'),'POSITIVE':('I_ARC','CL1'),'NULL':('I_ARC_0','I_ARC_1')};rebuilt={};comparisons=0;maxerr=0.
 for c,pair in pairs.items():
  stage='controls'if c in ('POSITIVE','NULL')else'pilot';saved=control if stage=='controls'else pilot
  rebuilt[c]={}
  for t in ('SB3L','FSL'):
   tab=table(rs[stage],*pair,t);rebuilt[c][t]=tab
   for name,v in tab.items():
    expected=saved['tables'][c][t][name]
    for a,b in [('AUC','AUC'),('power_negative','correct_two_bit_negative'),('power_positive','correct_two_bit_positive')]:
     err=abs(v[a]-expected[b]);maxerr=max(maxerr,err);assert err<1e-10,(c,t,name,a,v[a],expected[b]);comparisons+=1
    assert v['passes']==expected['passes']
 def anchor(S):
  total=0
  for i,j,f in TREE:
   total+=sum(a==b for a,b in zip(S[i][f+1:f+33],S[j][f+1:f+33]))
  return total
 anchorrows=[dict(r,features=[anchor(r['S']),*r['features'][1:]])for r in rs['controls']]
 anchors={c:{t:table(anchorrows,*pairs[c],t)['O01']for t in ('SB3L','FSL')}for c in ('POSITIVE','NULL')}
 for c,by in anchors.items():
  for t,v in by.items():assert abs(v['AUC']-control['anchor_tables'][c][t]['AUC'])<1e-10
 cgood=all(max([v['AUC']for v in rebuilt['POSITIVE'][t].values()]+[anchors['POSITIVE'][t]['AUC']])>=.90 for t in ('SB3L','FSL'))and all(.45<=v['AUC']<=.55 for by in rebuilt['NULL'].values()for v in by.values())and all(.45<=v['AUC']<=.55 for v in anchors['NULL'].values())and control['invariance']['passed']and all(v['label']=='FAILED_CONTROL'for v in control['faults'].values())
 from recount900 import independent
 faultdata=read(ROOT/control['fault_row_pin']['path']);faultlabels={}
 for name,item in faultdata['faults'].items():
  v=item['rows'];reason=None
  if any(r['feature_source']!='ciphertext_only'for r in v):reason='MACHINE_TAG_LEAK'
  tr={r['cipher_hash']for r in v if r['split']=='train'};te={r['cipher_hash']for r in v if r['split']=='test'}
  if tr&te:reason='TRAIN_TEST_OVERLAP'
  if name=='relabel_dependent_count'and any(not np.allclose(independent(r['S']),r['features'],rtol=1e-10,atol=1e-12)for r in v):reason='REMEASUREMENT'
  e=item['eye']
  if e and not(e.get('receipt')=='data/derived/messages.json'and e.get('committed')and e.get('freeze_verified')):reason='WRONG_EYE_RECEIPT'
  faultlabels[name]='FAILED_CONTROL'if reason else'CONTROLS_OK';assert faultlabels[name]==control['faults'][name]['label']
 labels={};passing={}
 for c in ('KW','SMALL'):
  passing[c]=[name for name in [f'O{i:02}'for i in range(1,17)]if any(rebuilt[x][t][name]['passes']for x in (['KW','KW_DOOR']if c=='KW'else['SMALL'])for t in ('SB3L','FSL'))]
  labels[c]='FAILED_CONTROL'if not cgood else'NO_SEPARATOR'if not passing[c]else'PILOT_SEPARATOR'
  assert passing[c]==pilot['passing'][c]==fr['passing'][c]
  if not fr['main_authorized']:assert labels[c]==pilot['labels'][c]['label']
 assert cgood==(control['final']['label']=='CONTROLS_OK')
 main=read(D/'MAIN.json');eye=read(D/'EYE_PLACEMENT.json')
 if main['status']=='NOT_RUN':
  assert not fr['main_authorized']and eye['raw_eye_reads']==0
  assert all(main['labels'][c]['label']==labels[c]for c in labels)
 else:
  for c,ok in main['separator'].items():
   cells=[r for r in main['tables']if r['contrast']in(['KW','KW_DOOR']if c=='KW'else['SMALL'])]
   separate=[name for name in passing[c]if all(r['AUC']>=.75 and r['Holm_p']<=.05 for r in cells if r['observable']==name)]
   assert ok==bool(separate)
   if not ok:labels[c]='NO_SEPARATOR';continue
   er=eye['contrasts'][c];lo,hi=er['LR95'];labels[c]='EYE_OUTSIDE_BOTH'if er['outside_both']else'SEPARATOR_PLACES_EYE'if(lo>0 or hi<0)and abs(er['LR_bits'])>=2 else'SEPARATOR_EYE_MIDDLE'
   if c=='KW'and labels[c]=='SEPARATOR_PLACES_EYE':
    other=eye['contrasts']['KW_DOOR'];a,b=other['LR95']
    if not((a>0 or b<0)and abs(other['LR_bits'])>=2 and other['LR_bits']*er['LR_bits']>0):labels[c]='SEPARATOR_EYE_MIDDLE'
   assert labels[c]==eye['labels'][c]['label']
 out=dict(passed=True,labels=labels,passing=passing,controls_pass=cgood,fault_labels=faultlabels,numeric_comparisons=comparisons,max_abs_difference=maxerr,rows={s:len(v)for s,v in rs.items()},tables=rebuilt,anchor_tables=anchors,model_formula='direct max-shifted exponent sum; bisect pair ranks; separate gate logic; no stats900 import',saved_rows_only=True)
 write(D/'REBUILD.json',out);checkpoint('label_rebuild_complete',labels=labels,comparisons=comparisons);return out
if __name__=='__main__':run()
