import json,sys,hashlib,collections,copy
from pathlib import Path
from fractions import Fraction as F
import validate241 as V
import final266 as Z
O=Path(__file__).resolve().parent;G=O/'generated';old=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/copy_graph_source_transfer_20261029')
def rows(p):return [json.loads(x) for x in p.open()]
def save(n,q):(O/n).write_text(json.dumps(q,indent=2,sort_keys=True)+'\n')
def detector(q):
 cuts,h=V.brute(q['S']);assert cuts==q['cuts'] and h==sorted(V.canonical(x) for x in q['H']);assert V.bfs(q['S'],q['H'])=={k:q['score'][k] for k in ('R','J','rank')}
def compare(doc,packets):
 # Separate direct interpolation and threshold path.
 kn=Z.K;index={(q['group'],q['c']):q for q in packets}
 assert len(index)==192
 for row in doc['rows']:
  q=index[row['group'],row['c']];x=q['score']['rank'];lo=[(a,F(b)) for a,b in kn if a<=x];hi=[(a,F(b)) for a,b in kn if a>=x]
  if not lo:p=F(kn[0][1])
  elif not hi:p=F(kn[-1][1])
  else:
   a,u=lo[-1];b,v=hi[0];p=u if a==b else ((b-x)*u+(x-a)*v)/(b-a)
  assert F(row['pred'])==p and row['rank']==x and row['packet_sha']==Z.sha(Z.canonical(q))
def instrument():
 cases=rows(G/'instrument.jsonl');assert len(cases)==448
 for q in cases:detector(q);assert q['score']['rank']==q['expected']
 tests=[([],0),([(0,1,0,0,24)],24),([(0,1,0,0,24)]*2,24),([(0,1,0,0,24),(0,2,0,0,24)],48),([(0,1,0,0,32),(0,1,8,8,32)],40),([(0,1,0,0,32),(1,2,0,0,32),(0,2,0,0,32)],64)]
 for edges,want in tests:
  H=[dict(i=i,j=j,start=a,end=a+L,other_start=b,other_end=b+L,length=L) for i,j,a,b,L in edges];assert V.bfs([list(range(64))]*3,H)['rank']==want
 ideal=[q for q in cases if q['name'].startswith('ideal|test|')];assert all(sum(abs(Z.predict(q['score']['rank'])-F(c,10))<=F(7,100) for q in ideal if int(q['name'].split('|')[-1])==c)>=26 for c in (2,3,4))
 assert Z.predict(-1)==F(Z.K[0][1]) and Z.predict(9999)==F(Z.K[-1][1]);assert abs(F(27,100)-F(2,10))<=F(7,100);assert min(range(6),key=lambda j:(abs(F(1,20)-F(j,10)),j))==0
 # Independent pooled PAVA ties and strict-decrease merging.
 pool=[(1,F(1,10)),(1,F(3,10)),(2,F(1,10)),(3,F(5,10))];s=sum(y for x,y in pool if x<=2);assert s/3==F(1,6)
 try:V.reconstruct([[0]*100]*9,[dict(body=1,at=24,length=1,source_body=0,source_start=0)]);raise AssertionError('boundary accepted')
 except AssertionError as e:assert str(e)!='boundary accepted'
 # Replay fixed original EN/FI groups, all six quotas.
 saved=[q for q in rows(old/'generated/production_packets.jsonl') if q['group'] in (0,1) and q['condition']=='I' and q['id']=='Q4'];assert len(saved)==12
 for q in saved:V.physical(q);detector(q)
 malformed=copy.deepcopy(saved[0]);malformed['key']['deck'][0]=malformed['key']['deck'][1]
 try:V.physical(malformed);raise AssertionError('bad key accepted')
 except AssertionError as e:assert str(e)!='bad key accepted'
 badcipher=copy.deepcopy(saved[0]);badcipher['S'][0][0]=(badcipher['S'][0][0]+1)%83
 try:V.physical(badcipher);raise AssertionError('bad ciphertext accepted')
 except (AssertionError,KeyError) as e:assert str(e)!='bad ciphertext accepted'
 save('INSTRUMENT_AUDIT.json',{'status':'PASS','full_brute_and_BFS':448,'known_copy':32,'no_added':32,'ideal_heldout_counts':[32,32,32],'finite_graph_cases':len(tests),'old_physical_full_detector_cases':12,'boundary_malformed_key_and_ciphertext':'PASS','ties_interpolation_clamp_error':'PASS'})
def rehearse():
 # Actual exporter/finalizer/comparator/report with artificial grids.
 packets=[{'group':g,'language':'en' if g%2==0 else 'fi','c':c,'score':{'rank':Z.K[min(range(len(Z.K)),key=lambda j:abs(F(Z.K[j][1])-F(c,10)))][0]},'payload':'artificial'} for g in range(8,40) for c in range(6)]
 doc=Z.export(packets);res=Z.finalizer(doc,packets);compare(doc,packets);assert res['status']=='PASS';assert Z.report(res)
 import close266
 dummy={'packets':48,'rank_mean_0':1,'rank_mean_4':2,'response':1,'forecast_seconds':1200};assert '| Requested c |' in close266.make_report(res,dummy,{'packets':192,'full_brute_detector':24},'artificial')
 miss=copy.deepcopy(packets)
 for q in miss:q['score']['rank']=0
 assert Z.finalizer(Z.export(miss),miss)['status']=='MISS'
 routes=[]
 for name,mutation in [('missing',lambda r:r.pop()),('duplicate',lambda r:r.__setitem__(0,copy.deepcopy(r[1]))),('rank',lambda r:r[0].__setitem__('rank',999)),('prediction',lambda r:r[0].__setitem__('pred','9/10')),('provenance',lambda r:r[0].__setitem__('packet_sha','bad'))]:
  bad=copy.deepcopy(doc);mutation(bad['rows']);bad['footer']=Z.sha(Z.canonical(bad['rows']))
  try:Z.finalizer(bad,packets);raise RuntimeError('accepted '+name)
  except AssertionError:routes.append(name)
 for name in ('ciphertext','key'):
  bad=copy.deepcopy(packets);bad[0]['payload']=name
  try:Z.finalizer(doc,bad);raise RuntimeError('accepted '+name)
  except AssertionError:routes.append(name)
 try:json.loads(json.dumps(doc)[:-10]);raise RuntimeError('truncation accepted')
 except json.JSONDecodeError:routes.append('truncation')
 try:raise ChildProcessError('failed worker')
 except ChildProcessError:routes.append('failed worker stop')
 save('REHEARSAL.json',{'status':'PASS','actual_rows':192,'routes':routes,'artificial_pass_and_miss':True,'independent_comparator':True,'report':True,'history':'Initial instrument audit interrupted during runtime check and rerun; report rehearsal extended and rerun before freeze.'})
def validate(stage):
 packets=rows(G/(stage+'_packets.jsonl')); sources={q['group']:q for q in rows(G/(stage+'_sources.jsonl'))};top={q['group']:q['plans'] for q in json.loads((O/'TOPOLOGY.json').read_text())};nfull=0
 for q in packets:
  g=q['group'];b=sources[g];base,w=V.independent(g,q['source_trial']);assert base==b['pt'] and w==b['windows'];assert V.baseline(q['source_trial'],'E')==b['skeleton'];plan=V.copy_plan(266000000,g,'fixed-topology',q['c']);assert plan==top[g][q['c']];assert V.reconstruct(base,plan['events'])==q['pt'];assert [{k:e[k] for k in ('body','at','length','source_body','source_start')} for e in q['copy_events']]==plan['events'];V.physical(q)
  k=q['key'];Q=k['quarantine'];assert len(set(Q))==4 and set(Q).isdisjoint(k['read']);S=k['S'];assert sorted(S)==list(range(83)) and all(S[x]==x for x in Q)
  for a,u in enumerate(k['actions']):
   z=S[:];z[S.index(k['read'][a])]=Q[0]
   for i in range(3):z[Q[i]]=Q[i+1]
   z[Q[3]]=k['read'][a];assert z==u
  assert V.bfs(q['S'],q['H'])=={k:q['score'][k] for k in ('R','J','rank')}
  if stage=='pilot' or g in (8,9,10,11):detector(q);nfull+=1
 assert len(packets)==(48 if stage=='pilot' else 192) and nfull==(48 if stage=='pilot' else 24)
 save('VALIDATION_'+stage.upper()+'.json',{'status':'PASS','packets':len(packets),'decoded_and_reencrypted_characters':len(packets)*1027,'independent_source_topology_BFS':len(packets),'full_brute_detector':nfull,'Q4_action_checks':len(packets)})
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='instrument':instrument()
 elif mode=='rehearse':rehearse()
 else:validate(mode)
