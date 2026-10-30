import json,pathlib,itertools
D=pathlib.Path(__file__).resolve().parent
# Separate literal oracle over complete windows, with explicit shared-body overlap.
def oracle(H):
 out={}
 for h in H:
  a,b=h['i'],h['j'];x,y=h['start'],h['other_start'];l=h['length'];w=(a,b,x,y,l) if a<b else (b,a,y,x,l)
  for u,v in h['arrows']:out.setdefault(tuple(sorted((u,v))),set()).add(w)
 retained={k:set() for k in ('A','B','F_DISJOINT','F_MULTIPAIR')}
 for e,ws in out.items():
  retained['A'].add(e)
  if len(ws)>1:retained['B'].add(e)
  for a,b in itertools.combinations(ws,2):
   if a[:2]!=b[:2]:retained['F_MULTIPAIR'].add(e)
   da={a[0]:(a[2],a[2]+a[4]),a[1]:(a[3],a[3]+a[4])};db={b[0]:(b[2],b[2]+b[4]),b[1]:(b[3],b[3]+b[4])}
   if all(max(da[t][0],db[t][0])>=min(da[t][1],db[t][1]) for t in da.keys()&db.keys()):retained['F_DISJOINT'].add(e)
 result={}
 for n,edges in retained.items():
  a=[set() for _ in range(83)]
  for x,y in edges:a[x].add(y);a[y].add(x)
  rest=set(range(83));sizes=[]
  while rest:
   stack=[rest.pop()];v=0
   while stack:
    x=stack.pop();v+=1
    for y in a[x]&rest:rest.remove(y);stack.append(y)
   sizes.append(v)
  result[n]=(len(edges),max(sizes))
 return result
fixtures=json.loads((D/'generated/fixture_windows.json').read_text());controls=json.loads((D/'CONTROLS.json').read_text());out={}
for name,z in fixtures.items():
 a=oracle(z['H']);b=controls['frozen_546'][name]
 assert all(a[k]==(b[k]['edges'],b[k]['component']) for k in a)
 out[name]=a
# Serialize and parse the same canonical shape used in reporting each possible pilot outcome.
def verdict(control,pilot,main):return 'FAILED_CONTROL' if not control else 'NOT_SEPARABLE' if not pilot else 'MISSING_MAIN' if main is None else 'FILTER_SEPARATES' if main<=.01 else 'FILTER_NOT_CONFIRMED'
cases={}
for name,args in {'PASS':(True,True,.001),'NOT_SEPARABLE':(True,False,None),'FAILED_CONTROL':(False,True,.001),'MISSING_MAIN':(True,True,None)}.items():
 data=json.loads(json.dumps({'inputs':args,'verdict':verdict(*args)},sort_keys=True));assert data['verdict']=={'PASS':'FILTER_SEPARATES','NOT_SEPARABLE':'NOT_SEPARABLE','FAILED_CONTROL':'FAILED_CONTROL','MISSING_MAIN':'MISSING_MAIN'}[name];cases[name]=data
(D/'FIXTURE_AUDIT.json').write_text(json.dumps({'status':'PASS','literal_incidence_and_BFS':out,'canonical_branch_rehearsal':cases},sort_keys=True,indent=2)+'\n')
