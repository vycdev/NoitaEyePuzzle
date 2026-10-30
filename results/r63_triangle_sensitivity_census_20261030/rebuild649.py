import census649 as c
import json,collections,time,itertools
c.clock('independent_rebuild_start');rows=json.loads((c.G/'rows.json').read_text()); groups=collections.defaultdict(dict)
for x in rows:groups[x['trial']][x['id']]=x

def assess(x,t):
 f={'P':x['passages']>=18,'X':x['extras']>=13,'closure':x['closure_status']!='UNKNOWN' and x['closures']>=69,'NC':x['noncommuting']>=119,'triangle':x['support']>=t and x['conflicts']==0,'offset':x['offset']>=4}
 other=all(f[k] for k in ['P','X','closure','NC']);joint=other and f['triangle']; e=sum(x['opportunities'][:4]);l=sum(x['opportunities'][4:8]);ret=e>0 and l>0 and 45<=x['S2']<=95 and 144*sum(x['lag'][:4])<=6*e and 144*sum(x['lag'][4:8])>=8*l
 return {'floors':f,'other':other,'J':joint,'C':joint and ret,'J6':joint and f['offset'],'C6':joint and ret and f['offset']}

result={}
for lang in ('all','en','fi'):
 trials=[t for t,g in groups.items() if lang=='all' or g['K0']['language']==lang]; z={};result[lang]=z
 for arm in c.ARMS:
  arr=[groups[t][arm] for t in trials];stat={};z[arm]=stat
  stat['n']=len(arr);stat['support_histogram']={str(k):v for k,v in sorted(collections.Counter(x['support'] for x in arr).items())};stat['conflicts']=dict(collections.Counter(str(x['conflicts']) for x in arr));stat['closure_status']=dict(collections.Counter(x['closure_status'] for x in arr));stat['bands']=dict(collections.Counter('<=22' if x['support']<=22 else '23-24' if x['support']<=24 else '25-26' if x['support']<=26 else '>=27' for x in arr))
  stat['thresholds']={}
  for t in c.TS:
   ds=[assess(x,t) for x in arr];stat['thresholds'][str(t)]={'floors':{f:sum(int(d['floors'][f]) for d in ds) for f in ('P','X','closure','NC','triangle','offset')},**{k:sum(int(d[k]) for d in ds) for k in ('other','J','C','J6','C6')}}
  stat['lost']={f'{a}_{b}':{k:sum(assess(x,a)[k] and not assess(x,b)[k] for x in arr) for k in ('J','C')} for a,b in ((23,25),(25,27))}
 z['paired']={}
 for ref in ('K0','R_6_3_NULL'):
  z['paired'][ref]={}
  for t in c.TS:
   z['paired'][ref][str(t)]={}
   for k in ('J','C','J6','C6'):
    delta=[int(assess(groups[n]['R_6_3'],t)[k])-int(assess(groups[n][ref],t)[k]) for n in trials];w=delta.count(1);l=delta.count(-1);z['paired'][ref][str(t)][k]={'wins':w,'losses':l,'ties':delta.count(0),'difference':(w-l)/len(trials) if trials else None}
original=json.loads((c.D/'SUMMARY.json').read_text());assert result==original
lines=['| population / arm | n | J 23/25/27 | C 23/25/27 | J6 23/25/27 | C6 23/25/27 |','|---|---:|---|---|---|---|']
for lang in ('all','en','fi'):
 for arm in c.ARMS:
  x=result[lang][arm];line=[f'{lang} / {arm}',str(x['n'])]+['/'.join(str(x['thresholds'][str(t)][m]) for t in c.TS) for m in ('J','C','J6','C6')];lines.append('| '+' | '.join(line)+' |')
assert '\n'.join(lines)+'\n'==(c.D/'TABLE.md').read_text()
missing={'early':sum(sum(x['opportunities'][:4])==0 for x in rows),'second':sum(sum(x['opportunities'][4:8])==0 for x in rows),'unknown_closure':sum(x['closure_status']=='UNKNOWN' for x in rows),'conflict':sum(x['conflicts']!=0 for x in rows)}
c.save('REBUILD.json',{'canonical_JSON_equal':True,'markdown_byte_equal':True,'rows':len(rows),'missing':missing,'independent_reconstruction':'All fields of full canonical summary JSON and Markdown rebuilt from saved independent measurement rows via separately expressed predicate and aggregation.'});c.clock('independent_rebuild_complete');print(json.dumps(missing))
