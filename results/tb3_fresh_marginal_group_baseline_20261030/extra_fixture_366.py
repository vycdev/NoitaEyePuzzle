import copy,json
import study_366 as s
D=s.G/'mixed_rehearsal';D.mkdir(exist_ok=False)
js=s.jobs(366100000,64,8,'fixture');rows=[]
for i,j in enumerate(js):
 length=34 if i%2 else 66
 a=[0,1]+[5]*length;b=[0,2]+[6]*length
 if i%3==1:
  for k in (1,5,17):b[1+k]=5
 elif i%3==2:
  for k in (1,5):b[1+k]=5
 S=[a,b]+[[10+k,20+k] for k in range(7)]
 v=s.count(S);assert v==s.recount(S)
 for arm in ('original','null'):rows.append({'trial':j['trial'],'language':'en' if j['trial']%9<3 else 'fi','arm':arm,'lag':v,'metrics':s.metrics(v)})
s.write(D/'rows.json',rows);ds=s.draws(js);s.write(D/'draws.json',ds);rows=json.loads((D/'rows.json').read_text());out=s.summarize(rows,json.loads((D/'draws.json').read_text()));s.write(D/'report.json',out)
x=out['original']['pooled']['ratio'];assert x['missing']>0 and x['infinite']>0 and x['n_valid']>0 and x['bootstrap_valid']==2000
assert any(r['metrics']['values']['ratio'] not in (None,'+Infinity') for r in rows)
assert len({tuple(r['lag']['o']) for r in rows})==2
s.write(s.O/'MIXED_FIXTURE.json',{'status':'PASS','ordering':'post-main independent rehearsal; pre-freeze fixture exercised mixed values in stats only','n_valid':x['n_valid'],'missing':x['missing'],'infinite':x['infinite'],'bootstrap_valid':x['bootstrap_valid'],'unequal_opportunities':True})
print(x['n_valid'],x['missing'],x['infinite'])
