import census as c,collections,json
from fractions import Fraction as F
c.stamp('extra_controls_before')
def block(t,l,b,r,k,n):return [dict(trial=t,language=l,book=b,id=a,C5=v,J5=v,S2=60) for a,v in zip(c.ARMS,(r,k,n))]
rows=[]
for i,(r,k) in enumerate([(0,0),(0,1),(1,0),(1,1)]):rows+=block(i,'en',1400,r,k,0)
rows+=block(4,'fi',11940,0,0,0)
z=c.writer(rows,c.G/'fixtures/transitions');p=z['books']['1400']['paired']['K0'];assert [p[x] for x in ('00','01','10','11')]==[1,1,1,1] and F(z['contrasts']['K0']['allocation'])==0
# Direction must be observable in the production paired consumer.
rows+=block(5,'en',1342,1,0,0);normal=c.summary(rows);swapped=[dict(x,id={'R_6_3':'K0','K0':'R_6_3'}.get(x['id'],x['id'])) for x in rows];wrong=c.summary(swapped);assert F(normal['contrasts']['K0']['allocation'])==-F(wrong['contrasts']['K0']['allocation']) and normal['contrasts']['K0']!=wrong['contrasts']['K0']
# Null consumer exercises a valid and failed null.
p={'S':[[0,1,2] for _ in range(9)],'H':[]};q={'S':[x[:] for x in p['S']],'null_receipt':{'P':list(range(83))}};c.nullcheck(q,p);q['S'][0][1]=0
try:c.nullcheck(q,p);raise RuntimeError('null mutant survived')
except AssertionError:pass
# Mutants enter actual measure consumers with controlled input features.
g={'passages':18,'extras':13,'closures':69,'closure_status':'AT_LEAST','noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'max_offsets':0};h=[0]*64;h[0]=6;h[4]=8;h[8]=31;o=[18]*8+[36]*56
oldg,oldl=c.graph,c.lags
p={'id':'R_6_3','trial':0,'language':'en','S':[[0,1]]*9,'H':[]}
try:
 c.graph=lambda s,H:g;c.lags=lambda s:(h,o);actual=c.measure(p);assert actual['J5'] and not actual['C5']
 # Mutating actual opportunities to a constant falsely passes the early gate.
 c.lags=lambda s:(h,[36]*64);assert c.measure(p)['C5'] and not actual['C5']
 # Inject report-only offset into the decision, and ignore UNKNOWN, then route each to the production writer.
 c.lags=lambda s:(h,[36]*64);truth=c.measure(p);bad=dict(truth,J5=truth['J5'] and g['max_offsets']>=4,C5=truth['C5'] and g['max_offsets']>=4);assert truth['C5'] and not bad['C5']
 gu=dict(g,closure_status='UNKNOWN');c.graph=lambda s,H:gu;unknown=c.measure(p);assert unknown['C5'] is None
 mutated=[dict(x) for x in rows];mutated[0]['C5']=unknown['C5'];assert c.writer(mutated,c.G/'fixtures/unknown')['status']=='UNDEFINED';mutated[0]['C5']=False;assert c.writer(mutated,c.G/'fixtures/ignored_unknown')['status']=='SUCCESS'
finally:c.graph,c.lags=oldg,oldl
# Deletion normalization as a deliberate real table consumer mutation.
full=c.summary(rows);delete=c.summary(rows,1400);retained=[v for b,v in full['books'].items() if b!='1400'];wrongweight=sum(F(v['weight_sum']) for v in retained);assert wrongweight!=1 and F(delete['weight_sum'])==1
c.put(c.D/'EXTRA_CONTROLS.json',{'status':'PASS','real_consumers':['paired role swap','constant opportunities in measure','offset added to J5','ignored UNKNOWN in writer','wrong deletion weights in summary','null FAIL in nullcheck'],'paired_states':[1,1,1,1],'paired_cancellation':True,'note':'Controls completed after initial pilot; initial main was interrupted during loading with no rows; pilot rerun before census.'});c.stamp('extra_controls_checkpoint');print('extra controls PASS')
