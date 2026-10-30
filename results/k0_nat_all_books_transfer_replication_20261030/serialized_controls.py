import copy,json
import calibrate as c
p=c.P/'generated'; q=c.readrows(p/'dev/raw.jsonl')[0];expected=c.score(q)
for typ in ('double','guard','opening','map','pull','action','reset'):
 x=copy.deepcopy(q)
 if typ=='double':x['S'][0][1]=x['S'][0][0]
 elif typ=='guard':x['key']['actions'][0][x['key']['read'][0]]=x['key']['read'][0];x['key_hash']=c.js_hash(x['key'])
 elif typ=='opening':x['S'][0][0]=(x['S'][0][0]+1)%83
 elif typ=='map':
  assert x['H'];x['H'][0]['arrows'][0][1]=(x['H'][0]['arrows'][0][1]+1)%83
 elif typ=='pull':x['key']['read'][0],x['key']['read'][1]=x['key']['read'][1],x['key']['read'][0];x['key_hash']=c.js_hash(x['key'])
 elif typ=='action':x['key']['actions'][0],x['key']['actions'][1]=x['key']['actions'][1],x['key']['actions'][0];x['key_hash']=c.js_hash(x['key'])
 elif typ=='reset':x['S'][1]=x['S'][0][:len(x['S'][1])]
 # Actual serialized scoring path, freshly rehashed keys.
 f=p/'dev'/('fault_'+typ+'.jsonl');f.write_text(json.dumps(x)+'\n')
 try:c.scoring(f,p/'dev'/('fault_'+typ+'_score.jsonl'))
 except (AssertionError,ValueError,IndexError,KeyError):pass
 else:raise AssertionError(typ)
print('serialized physical faults rejected')
