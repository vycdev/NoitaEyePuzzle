import census as c, json, time, itertools
from fractions import Fraction
c.stamp('controls_before')
base={'passages':18,'extras':13,'closures':69,'closure_status':'AT_LEAST','noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'max_offsets':0}
def decision(g,h,o,d=0):
 if g['closure_status']=='UNKNOWN': return None,None
 j=g['passages']>=18 and g['extras']>=13 and g['closures']>=69 and g['noncommuting']>=119 and g['triangle_agreements']>=25 and g['triangle_failures']==0
 if sum(o[:4])==0 or sum(o[4:8])==0:return j,None
 return j, j and d==0 and 45<=sum(h[:32])<=95 and sum(h[:4])*144<=6*sum(o[:4]) and sum(h[4:8])*144>=8*sum(o[4:8])
# Exercise production measure by replacing only its input-derived graph and lag counters.
oldg,oldl=c.graph,c.lags
try:
 def run(g,h,o,d=0):
  c.graph=lambda s,H:g;c.lags=lambda s:(h,o)
  p={'id':'R_6_3','trial':0,'language':'en','S':[[0,0] if d else [0,1]]*9,'H':[]}
  z=c.measure(p);assert (z['J5'],z['C5'])==decision(g,h,o,d);return z
 h=[0]*64;o=[36]*64;h[0]=6;h[4]=8;h[8]=31
 assert run(base,h,o)['C5'] is True
 for key,limit in [('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25)]:
  for val,expected in [(limit-1,False),(limit,True)]:
   g=dict(base,**{key:val});assert run(g,h,o)['J5']==expected
 assert run(dict(base,closure_status='UNKNOWN'),h,o)['C5'] is None
 assert run(dict(base,triangle_failures=1),h,o)['J5'] is False
 assert run(dict(base,max_offsets=0),h,o)['J5'] is True
 for total,expected in [(44,False),(45,True),(95,True),(96,False)]:
  v=h.copy();v[8]=total-14;assert run(base,v,o)['C5']==expected
 v=h.copy();v[0]=7;v[8]-=1;assert not run(base,v,o)['C5']
 v=h.copy();v[4]=7;v[8]+=1;assert not run(base,v,o)['C5']
 assert run(base,h,[0]*64)['C5'] is None
 assert not run(base,h,o,1)['C5']
finally:c.graph,c.lags=oldg,oldl
seq=[[0,1,2,3],[0,1,9],[0,1,9,3,4]]+[[i+10] for i in range(6)]
a,b=c.lags(seq);assert (a,b)==c.lags2(seq) and b[0]==1 and a[0]==1
fix=c.fixture();sensitivity=c.sensitivity()
# 4096-block writer, bootstrap, rebuild and planted shift are exercised before pilot.
z=json.loads((c.G/'fixtures/shape512/tables.json').read_text());assert z['n']==4096
rows=[]
for book,v in z['books'].items():
 for i in range(v['n']):
  for j,arm in enumerate(c.ARMS):rows.append(dict(trial=int(book)*10000+i,language=v['language'],book=int(book),id=arm,C5=(i%5==0 if j==0 and book=='1400' else False),J5=False,S2=60))
w=c.writer(rows,c.G/'fixtures/full4096');assert Fraction(w['contrasts']['K0']['equal_book'])>0 and Fraction(w['deletions']['1400']['contrasts']['K0']['equal_book'])==0
boot=c.bootstrap(rows);c.put(c.G/'fixtures/full4096/bootstrap.json',boot);assert boot==c.bootstrap(json.loads(json.dumps(rows)))
assert c.writer(rows,c.G/'fixtures/full4096rebuild')==w
assert (c.G/'fixtures/full4096/table.md').read_bytes()==(c.G/'fixtures/full4096rebuild/table.md').read_bytes()
c.put(c.D/'CONTROLS.json',{'status':'PASS','prior_fixture':fix,'instrument':sensitivity,'boundaries':'all five floors, closure UNKNOWN, conflict, S2 44/45/95/96, early 6/7, next 7/8, no-double and zero denominator','lag':'first mismatch, unequal lengths, actual opportunities, two independent counters','full_shape':4096,'bootstrap_draws':2000,'book_local_shift':'positive full; zero after deleting book 1400','writer_rebuild':'JSON and Markdown','limitations':'instrument reuses the independent step 647 fixture and production writer, not 644 reducers'})
c.stamp('controls_checkpoint');print('controls PASS',flush=True)
