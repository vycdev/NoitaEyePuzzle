import census649 as c
import json,collections,itertools,pathlib,time,hashlib,random,statistics,sys
D,G=c.D,c.G

def literal(q):
 # Independent triple enumeration indexed by directed endpoint, composing at each overlapping position.
 E=[]
 for h in q['H']:
  m=dict(h['arrows']);E.append((h['i'],h['j'],h['start'],h['end'],h['offset'],m));E.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in m.items()}))
 idx=collections.defaultdict(list)
 for e in E:idx[e[0],e[1]].append(e)
 maximum=conflicts=paths=0
 for i,j,k in itertools.permutations(range(9),3):
  for a in idx[i,j]:
   for b in idx[j,k]:
    for d in idx[k,i]:
     if a[4]+b[4]+d[4]!=0:continue
     positions=[p for p in range(a[2],a[3]) if b[2]<=p+a[4]<b[3] and d[2]<=p+a[4]+b[4]<d[3]]
     if not positions:continue
     labels={q['S'][i][p] for p in positions}; err=sum(d[5][b[5][a[5][v]]]!=v for v in labels);conflicts+=err;paths+=1
     if not err:maximum=max(maximum,len(labels))
 return maximum,conflicts,paths

def report(rows):
 groups={}
 for r in rows:groups.setdefault(r['trial'],{})[r['id']]=r
 if any(set(x)!=set(c.ARMS) for x in groups.values()):raise ValueError('missing arm')
 output={}
 for lang in ('all','en','fi'):
  blocks=[x for x in groups.values() if lang=='all' or x['K0']['language']==lang];z={}
  for arm in c.ARMS:
   a=[x[arm] for x in blocks];d={str(t):[c.decide(r,t) for r in a] for t in c.TS}
   z[arm]={'n':len(a),'support_histogram':{str(k):v for k,v in sorted(collections.Counter(r['support'] for r in a).items())},'conflicts':dict(collections.Counter(str(r['conflicts']) for r in a)),'closure_status':dict(collections.Counter(r['closure_status'] for r in a)),'thresholds':{str(t):{'floors':{f:sum(v['floors'][f] for v in d[str(t)]) for f in ('P','X','closure','NC','triangle','offset')},**{k:sum(v[k] for v in d[str(t)]) for k in ('other','J','C','J6','C6')}} for t in c.TS},'lost':{f'{lo}_{hi}':{'J':sum(c.decide(r,lo)['J'] and not c.decide(r,hi)['J'] for r in a),'C':sum(c.decide(r,lo)['C'] and not c.decide(r,hi)['C'] for r in a)} for lo,hi in ((23,25),(25,27))},'bands':dict(collections.Counter('<=22' if r['support']<23 else '23-24' if r['support']<25 else '25-26' if r['support']<27 else '>=27' for r in a))}
  z['paired']={}
  for ref in ('K0','R_6_3_NULL'):
   z['paired'][ref]={}
   for t in c.TS:
    z['paired'][ref][str(t)]={}
    for k in ('J','C','J6','C6'):
     pairs=[(c.decide(x['R_6_3'],t)[k],c.decide(x[ref],t)[k]) for x in blocks];w=sum(a and not b for a,b in pairs);l=sum(b and not a for a,b in pairs)
     z['paired'][ref][str(t)][k]={'wins':w,'losses':l,'ties':len(pairs)-w-l,'difference':(w-l)/len(pairs) if pairs else None}
  output[lang]=z
 return output

def markdown(rep):
 s=['| population / arm | n | J 23/25/27 | C 23/25/27 | J6 23/25/27 | C6 23/25/27 |','|---|---:|---|---|---|---|']
 for lang in ('all','en','fi'):
  for arm in c.ARMS:
   x=rep[lang][arm];s.append('| '+lang+' / '+arm+' | '+str(x['n'])+' | '+' | '.join('/'.join(str(x['thresholds'][str(t)][k]) for t in c.TS) for k in ('J','C','J6','C6'))+' |')
 return '\n'.join(s)+'\n'

def writer(rows,mode='ok'):
 if mode=='exhausted':raise TimeoutError('budget exhausted')
 if mode=='failed_control':raise ValueError('failed control')
 rep=report(rows)
 if mode=='discrepancy':raise ValueError('discrepancy')
 return json.dumps(rep,sort_keys=True,indent=2,allow_nan=False)+'\n',markdown(rep)

def controls(q):
 r=c.measure(q);assert literal(q)==(r['support'],r['conflicts'],r['paths']);assert all(c.physical(q['key'],p)==s and c.physical(q['key'],s,True)==p for p,s in zip(q['pt'],q['S']))
 base=dict(r,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,offset=4,conflicts=0,lag=[6,0,0,0,8,0,0,0,31]+[0]*55,opportunities=[36]*64,S2=45)
 for support in range(22,28):
  for t in c.TS:assert c.decide(dict(base,support=support),t)['J']==(support>=t)
 for cl,status,yes in ((68,'EXACT',False),(69,'AT_LEAST',True),(69,'UNKNOWN',False)):assert c.decide(dict(base,support=27,closures=cl,closure_status=status),23)['J']==yes
 assert not c.decide(dict(base,support=27,conflicts=1),23)['J']
 assert c.decide(dict(base,support=27,offset=3),23)['J'] and not c.decide(dict(base,support=27,offset=3),23)['J6']
 assert c.decide(dict(base,support=27),23)['C']
 for key,val in [('S2',44),('S2',96),('opportunities',[0]*64)]:assert not c.decide(dict(base,support=27,**{key:val}),23)['C']
 dup=dict(q,H=q['H']+[q['H'][0]]);assert c.triangle(dup)[:2]==c.triangle(q)[:2]
 missing=dict(q,H=q['H'][:-1]);assert literal(missing)==c.triangle(missing)[:3]
 fake=[dict(r,id=a) for a in c.ARMS];p,m=writer(fake);assert '1/0/0' in m and json.loads(p)['all']['K0']['thresholds']['23']['J']==1
 assert json.loads(writer([])[0])['all']['K0']['n']==0
 for rows,mode in [(fake[:-1],'ok'),(fake,'discrepancy'),(fake,'failed_control'),(fake,'exhausted')]:
  try:writer(rows,mode);raise AssertionError('unhandled control')
  except (ValueError,TimeoutError):pass
 c.save('CONTROLS.json',{'status':'PARTIAL','physical_trial':q['trial'],'literal_graph':literal(q),'checks':['support 22-27','closure 68/69/UNKNOWN','conflict veto','offset only','S2 and zero denominator','duplicate and missing physical edge','positive and empty report','missing/discrepancy/failed-control/exhausted report'], 'not_exercised':['actual faulty implementations','full-size C sensitivity instrument','touching edge and reversed witness literals','all occupancy boundaries','above-27 physical certificate']})

if __name__=='__main__':
 c.clock('controls_start');qs=c.load();q=next(x for x in qs if x['id']=='K0' and x['trial']==632300004);controls(q);c.clock('controls_complete')
 print('controls diagnostic complete')
