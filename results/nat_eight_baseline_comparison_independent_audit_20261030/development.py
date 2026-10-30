import audit as a, json, pathlib, copy, hashlib
p=a.P/'generated'/'development';p.mkdir(parents=True,exist_ok=False)
checks=[]
def check(name,condition):
 assert condition,name;checks.append(name)
def eq(x,y):
 x=a.parse(x);y=a.parse(y);r=a.compare(x,y,'rational');t=a.compare(x,y,'tuple');check('dual '+repr((x,y)),r==t);return r
for x,y in [('0','-0'),('0.0','0e1000'),('1.000','10e-1'),('1e-1000','10e-1001'),('9007199254740993','9007199254740993.0'),('"ä"','"\\u00e4"')]:check('equal '+x,not eq(x,y)[0])
for x,y in [('1','1.0000000000000002'),('9007199254740993','9007199254740992'),('true','1'),('false','0'),('[1,2]','[2,1]'),('{"a":1}','{}')]:check('different '+x,bool(eq(x,y)[0]))
for x in ['{"a":1,"a":2}','NaN','Infinity','01','[1,]']:
 try:a.parse(x);raise AssertionError(x)
 except (ValueError,json.JSONDecodeError):checks.append('reject '+x)
ids=list(range(441000000,441000008));a.IDS=ids
pack=[];scores=[]
for i,id in enumerate(ids):
 lang='en' if i%2 else 'fi';wrapper={'trial':id,'id':'NAT','stage':'pilot','control':False,'language':lang}
 packet=dict(wrapper,pt=['ä',i],key={'k':i},S=[[i,0]],book={'id':i,'language':lang,'start':0},source_hash='abc',base_source_hash='def',histograms=[i],base_histograms=[i],key_hash='xyz',gap=None,source_attempts=1,Q={'r':[0.0,1.0]},H=[{'arrow':[i,1]}])
 score=dict(wrapper,E8=.4,S2=100,joint=True,triangle_agreements=25,triangle_failures=0,hits={k:True for k in ['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']},Q=packet['Q'],detector={'arrow':[0,1]})
 pack.append(packet);scores.append(score)
def serialize(xs):return ''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in xs)
def load(xs):return [a.parse(s) for s in serialize(xs).splitlines()]
def route(pp,ss,qq,tt):
 arr=list(map(load,[pp,ss,qq,tt]));return a.analyze(arr,range(8)),a.summary(arr)
(rows,diffs),su=route(pack,scores,pack,scores);check('full route MATCH',a.render(rows,diffs,su).startswith('MATCH: physical 8/8'))
check('INCOMPLETE renderer',a.render(rows[:2],diffs,su).startswith('INCOMPLETE'))
for name,layer,mutation in [('physical','physical',lambda p,s:p[0]['pt'].__setitem__(0,'changed')),('companion','companion',lambda p,s:p[0].__setitem__('gap',1)),('detector','companion',lambda p,s:p[0]['H'][0]['arrow'].__setitem__(0,99)),('score','score',lambda p,s:s[0].__setitem__('E8',.5)),('hash','companion',lambda p,s:p[0].__setitem__('source_hash','changed'))]:
 q=copy.deepcopy(pack);t=copy.deepcopy(scores);mutation(q,t);b=serialize(q).encode()+serialize(t).encode(); checksum=hashlib.sha256(b).hexdigest();(rr,dd),_=route(pack,scores,q,t)
 check(name+' rehashed '+checksum[:8],rr[0]['fields'][layer]['semantic']>0 and not rr[0]['full_match'] and a.render(rr,dd,su).startswith('DISCREPANCY'))
check('report perturbation',a.render(rows,diffs,su)!=a.render(rows,diffs,dict(su,E8_median=.7)))
# Validate selected carrier inventory independently on artificial serialized wrappers.
def valid(pp):
 return len(pp)==8 and [x['trial'] for x in pp]==ids and len({x['trial'] for x in pp})==8 and sum(x['language']=='en' for x in pp)==4 and sum(x['language']=='fi' for x in pp)==4
check('normal inventory',valid(pack));check('missing record',not valid(pack[:-1]));check('duplicate record',not valid(pack[:-1]+pack[:1]));check('swapped trial order',not valid([pack[1],pack[0]]+pack[2:]));q=copy.deepcopy(pack);q[0]['language']='en';check('language imbalance',not valid(q))
for d in ['first','empty']:
 dest=p/d;dest.mkdir();
 for n,x in zip(a.FILES,[pack,scores,pack,scores]):(dest/n).write_text(serialize(x))
 arr=[[a.parse(s) for s in (dest/n).read_text().splitlines()] for n in a.FILES];rr,dd=a.analyze(arr,range(8));o={'rows':rr,'diffs':dd,'summary':a.summary(arr),'report':a.render(rr,dd,a.summary(arr))};a.write(dest/'result.json',o)
check('empty directory reconstructed complete result',(p/'first/result.json').read_bytes()==(p/'empty/result.json').read_bytes())
a.write(a.P/'DEVELOPMENT.json',{'status':'PASS','checks':checks,'count':len(checks),'fixture_ids':ids,'note':'Synthetic serialized wrapper route; rehashed content faults tested semantically.'})
print('development checks',len(checks))
