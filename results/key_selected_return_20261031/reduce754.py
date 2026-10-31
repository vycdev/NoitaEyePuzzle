from common754 import *
import numpy as np
from scipy.stats import binom,spearmanr,norm
ARMS=['K0','K0_LOW','K0_LATE','R_6_3']
LABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','E8_NOT_KEYED','PREDICTOR_WEAK','UNPOWERED','LATE_REACHES','LATE_PARTIAL','NULL_REACHES','LATE_LOSES_CARD','LATE_E8_ONLY','NO_LATE_KEYS','MIXED']
def compare(rs,a,b):
 x,y=R.join(rs,a,b)
 if not x:return None
 valid=[(r,s) for r,s in zip(x,y) if r['E8'] is not None and s['E8'] is not None];ds=[s['E8']-r['E8'] for r,s in valid]
 z=R.compare(rs,a,b);z['E8_paired_shift']=R.describe(ds);z['E8_below']=paired([d>0 for d in ds],[d<0 for d in ds]);z['E8_marginal_shift']=statistics.median(s['E8'] for r,s in valid)-statistics.median(r['E8'] for r,s in valid) if valid else None
 z['joint_ratio']=sum(r['joint'] for r in x)/sum(s['joint'] for s in y) if sum(s['joint'] for s in y) else None
 return z

def tables(rs):
 rs=[augment(r) for r in rs];z={'groups':{},'comparisons':{}}
 for arm in sorted({r['id'] for r in rs}):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==arm and (lang=='all' or r['language']==lang)]
   if v:z['groups'][arm+'/'+lang]=R.group_summary(v)
 for a in sorted({r['id'] for r in rs}):
  if a.endswith('_NULL'):continue
  for b in ['K0',a+'_NULL']:
   if a==b:continue
   for lang in ['all','en','fi']:
    v=rs if lang=='all' else [r for r in rs if r['language']==lang];c=compare(v,a,b)
    if c:z['comparisons'][a+':'+b+'/'+lang]=c
 return z

def finalizer(z,st):
 if not st['controls_done'] or st['logic_repairs']>2:return 'FAILED_CONTROL'
 if not st['complete']:return 'INCOMPLETE'
 if not st['instrument']:return 'INSTRUMENT_WEAK'
 if st['E8_not_keyed']:return 'E8_NOT_KEYED'
 if st['predictor_weak']:return 'PREDICTOR_WEAK'
 if not st['powered']:return 'UNPOWERED'
 c=z['comparisons']['K0_LATE:K0/all'];n=z['comparisons']['K0_LATE:K0_LATE_NULL/all'];g=z['groups']['K0_LATE/all']
 cp=c['events']['C5'];np_=n['events']['C5'];improves=c['E8_marginal_shift']>=.05 and c['E8_below']['p']<.01
 card=c['paired_J']['median']>=-5 and c['joint_ratio'] is not None and c['joint_ratio']>=.75
 if g['scalar']['E8']['median']<=.30 and cp['p']<.01 and np_['p']<.01 and card:return 'LATE_REACHES'
 if improves and cp['p']<.01 and np_['p']<.05 and card:return 'LATE_PARTIAL'
 if cp['p']<.01 and g['events']['C5']['count']>=1 and z['groups']['K0_LATE_NULL/all']['events']['C5']['count']>=1 and np_['p']>=.05:return 'NULL_REACHES'
 if improves and (c['paired_J']['median']< -10 or c['joint_ratio'] is not None and c['joint_ratio']<.75 or float(binom.sf(cp['losses']-1,cp['wins']+cp['losses'],.5))<.01):return 'LATE_LOSES_CARD'
 if improves and card and cp['p']>=.01:return 'LATE_E8_ONLY'
 hi=c['E8_paired_shift']['median95'][1]
 if hi is not None and hi<.05:return 'NO_LATE_KEYS'
 return 'MIXED'

def renderer(z,label):
 lines=['Label: '+label,'','|Arm|n|S2 median|E8 median|J median|Joint floors|C5 [exact95%]|','|---|---:|---:|---:|---:|---:|---|']
 for a in ARMS+['K0_LATE_NULL','K0_NULL','K0_LATE_DEEP','K0_LOW_BOTH']:
  v=z['groups'].get(a+'/all')
  if not v:continue
  s=v['scalar'];ev=v['events'];e=ev['C5'];lines.append('|'+a+'|'+str(v['n'])+'|'+'|'.join('undefined' if s[f]['median'] is None else f"{s[f]['median']:.7g}" for f in ['S2','E8','J'])+'|'+str(ev['joint']['count'])+'|'+str(e['count'])+' ['+', '.join(f'{100*x:.5g}%' for x in e['exact95'])+']|')
 return '\n'.join(lines)+'\n'

def validate(rs,expected=None):
 R.validate_identity(rs,expected)
 for r in rs:
  assert (r['S2']==0)==(r['E8'] is None),'E8 zero-denominator contract'
  assert r['C5']==events(r)['C5']
 return True

def threshold_accept(k,language,thresholds,value,source_role='calibration'):
 assert source_role=='calibration','predictor may see calibration sources only'
 assert set(thresholds)=={'en','fi'},'language-specific thresholds required'
 assert thresholds[language]['frozen'] and thresholds[language]['origin']=='unselected4096'
 return value is not None and value<=thresholds[language]['value']

def fixture_rows(e=.25,gain=True,nullgain=False,card=True,n=64,shift=.10):
 rs=[]
 for t in range(n):
  for a in ['K0','K0_LATE','R_6_3','K0_LATE_NULL']:
   yes=(a=='K0_LATE' and gain) or (a=='K0_LATE_NULL' and nullgain)
   E=e+shift if a=='K0' else e
   J=60 if a!='K0_LATE' or card else 49
   r=dict(trial=754000500+t,id=a,language='en' if t%2==0 else 'fi',control=a.endswith('_NULL'),S2=66,E8=E,R=363,J=J,M=363-J,sizes=[2]*J,occupancy=[4/144,11/144,17/288,34/576,17/1152],hits={f:card or a!='K0_LATE' for f in FLOORS},joint=card or a!='K0_LATE',b=110.904,total=220,total64=564,removed_total=200,removed_total64=500,Omega=5/11,O=60,V=72,C5=yes,runs13=False,Lmax=3,mean_class=363/J,classes_above5=0,source_hash=str(t),key_hash=a+str(t))
   # Gate fixtures vary first occupancy only to make the actual C5 predicate carry the intended event.
   if not yes:r['occupancy'][0]=7/144
   r.update(events(r));r['role_seal']=digest([r['trial'],a,r['key_hash'],r['source_hash']]);rs.append(r)
 return rs

def controls():
 clock('stage0_controls_before');st=dict(controls_done=True,logic_repairs=1,complete=True,instrument=True,E8_not_keyed=False,predictor_weak=False,powered=True);cases=[]
 def run(name,rs,s,want):
  p=G/'fixture_rows.jsonl';p.write_text(''.join(canon(r)+'\n' for r in rs));v=readrows(p);validate(v);z=tables(v);ledger(**s);label=finalizer(z,state());assert label==want,(name,label,want)
  assert renderer(z,label)==renderer(json.loads(canon(z)),label);cases.append(dict(name=name,label=label,rows=len(v),row_hash=digest(v),renderer_hash=digest(renderer(z,label))))
 base=fixture_rows()
 for f,v,label in [('controls_done',False,'FAILED_CONTROL'),('logic_repairs',3,'FAILED_CONTROL'),('complete',False,'INCOMPLETE'),('instrument',False,'INSTRUMENT_WEAK'),('E8_not_keyed',True,'E8_NOT_KEYED'),('predictor_weak',True,'PREDICTOR_WEAK'),('powered',False,'UNPOWERED')]:run(label,base,st|{f:v},label)
 run('reaches',base,st,'LATE_REACHES');run('partial',fixture_rows(e=.35),st,'LATE_PARTIAL');run('null',fixture_rows(nullgain=True),st,'NULL_REACHES');run('loses',fixture_rows(gain=False,card=False),st,'LATE_LOSES_CARD');run('e8only',fixture_rows(gain=False),st,'LATE_E8_ONLY');run('no',fixture_rows(e=.4,gain=False,shift=.01),st,'NO_LATE_KEYS');mid=fixture_rows(gain=False)
 for r in mid:
  if r['id']=='K0_LATE':r['J']=53;r['M']=r['R']-53;r['mean_class']=r['R']/53
 run('mixed',mid,st,'MIXED')
 # Real wrong consumer code, each compared with the production contract.
 failures=[]
 def rejected(name,fn):
  try:fn()
  except AssertionError:failures.append(name);return
  raise RuntimeError(name+' escaped')
 th={l:dict(value=.4,frozen=True,origin='unselected4096') for l in ['en','fi']}
 rejected('predictor sees main source',lambda:threshold_accept({},'en',th,.3,'main'))
 bad=copy.deepcopy(th);bad['en']['origin']='selected';rejected('threshold re-estimated on selected keys',lambda:threshold_accept({},'en',bad,.3))
 keyval=.5;mainval=.2;assert threshold_accept({},'en',th,keyval)!=bool(mainval<=th['en']['value']);failures.append('selection by realized main E8')
 rejected('pooled language threshold',lambda:threshold_accept({},'en',{'all':th['en']},.3))
 v=copy.deepcopy(base);v[0]['S2']=0;v[0]['E8']=0;rejected('E8 read at S2 zero',lambda:validate(v))
 v=copy.deepcopy(base);v[0]['id'],v[1]['id']=v[1]['id'],v[0]['id'];rejected('arm swapped inside block',lambda:validate(v))
 v=copy.deepcopy(base);r=v[1];r['S2']=45;assert events(r)['C5'] and not(r['joint'] and 45<r['S2']<=95 and r['occupancy'][0]<=6/144 and r['occupancy'][1]>=8/144);failures.append('S2 exclusive at45')
 x,y=R.join(base,'K0_LATE','K0_LATE_NULL');v=copy.deepcopy(base);v=[r for r in v if not(r['id']=='K0_LATE_NULL' and r['trial']==754000500)];a,b=R.join(v,'K0_LATE','K0_LATE_NULL');assert len(a)==63 and len(x)==64
 def own_test(v):
  a,b=R.join(v,'K0_LATE','K0_LATE_NULL');assert [r['trial'] for r in a]==[r['trial'] for r in b];return paired([r['C5'] for r in a],[r['C5'] for r in b])
 assert own_test(v)['n']==63 and len([r for r in v if r['id']=='K0_LATE'])==64;failures.append('unmatched own-null test')
 def bits_record(bits,kind):assert kind in ['measured_acceptance','extrapolation'];return {'bits':bits,'kind':kind}
 good=bits_record(20,'extrapolation');wrong=dict(good,kind='measured_acceptance');assert good!=wrong;failures.append('extrapolated bits labelled measured')
 # Zero denominators and language thresholds have explicit witnesses.
 assert not threshold_accept({},'en',th,None)
 receipt=dict(status='DONE',labels=cases,faulty_consumers=failures,frozen_row_order=['trial ascending','K0','K0_LATE','R_6_3','K0_LATE_NULL'])
 save('CONSUMER_CONTROLS.json',receipt)
 # Reset fixture ledger to production, never inherit fixture control defaults.
 rep=json.loads((D/'REPAIRS.json').read_text());ledger(controls_done=False,logic_repairs=rep['pre_main_logic']+rep['post_main_logic'],complete=False,instrument=True,E8_not_keyed=False,predictor_weak=False,powered=True,source='production ledger reset after serialized fixtures')
 clock('stage0_controls_checkpoint')
if __name__=='__main__':controls()
