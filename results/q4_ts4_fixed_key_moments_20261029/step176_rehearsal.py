import os,sys,json,itertools,importlib.util,hashlib,collections,datetime
os.environ['PYTHONDONTWRITEBYTECODE']='1'
P='results/q4_ts4_fixed_key_moments_20261029/'
s=importlib.util.spec_from_file_location('step176',P+'step176.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def pairtrace(k,left,right):
 x=m.state(k);y=m.state(k); checks=0
 for a,b in zip(left,right):
  D=m.delta(x[0],y[0]); sx=x[0][:];sy=y[0][:]; nx,c=m.tick(k,x,a);ny,d=m.tick(k,y,b)
  if k['id']=='Q4':
   assert m.delta(nx[0],ny[0])==m.comp(m.inv(k['actions'][a]),m.comp(D,k['actions'][b]));assert (c==d)==(D[k['read'][b]]==k['read'][a]);checks+=1
  x,y=nx,ny
 return checks

def main():
 m.stamp('begin expanded deterministic capability rehearsal')
 # Validate actual saved hand-key state transitions against trace and independent simulator.
 hand=json.load(open(m.P+'HAND_TS4.json'));k=hand['key'];s0=m.state(k)
 for i,a in enumerate(hand['input']):
  old=hand['states'][i];assert s0[0]==old['deck'] and s0[1]==old['history'];s0,c=m.tick(k,s0,a);assert c==old['c']
 assert m.physical(k,hand['input'])==(hand['output'],hand['guards'])
 # Prove two same-projection pair states are reachable, from explicitly supplied distinct reset decks.
 states=[]
 for b in (0,1):
  pair=[]; initials=[]
  for a in (0,b):
   z=dict(k);z['deck']=m.inv(k['actions'][a]);st,c=m.tick(z,m.state(z),a);assert st[0]==list(range(83));pair.append(st);initials.append(z['deck'])
  outcomes=[]
  for a in range(5):
   x,c=m.tick(k,[pair[0][0][:],pair[0][1][:],pair[0][2],0],a);y,d=m.tick(k,[pair[1][0][:],pair[1][1][:],pair[1][2],0],a);outcomes.append([c,d,x[3],y[3]])
  states.append({'initial_decks':initials,'fork_letters':[0,b],'histories':[x[1] for x in pair],'recent':[x[2] for x in pair],'delta':m.delta(pair[0][0],pair[1][0]),'outcomes':outcomes,'mean':sum(c==d for c,d,_,_ in outcomes)/5})
 assert states[0]['delta']==states[1]['delta'] and states[0]['mean']==1 and states[1]['mean']==0
 # Hand guard transition: changing the recent face alone changes its deterministic action.
 gbase=[list(range(83)),[0],None,0];gg=[list(range(83)),[0],1,0]
 a,ca=m.tick(k,gbase,0);b,cb=m.tick(k,gg,0);assert a[3]==0 and b[3]==1 and ca!=cb; guard_counts=[a[3],b[3]]
 # Four-site exact finite paths: commuting actions and noncommuting actions; test reverse composition.
 I=list(range(4));X=[1,0,2,3];Y=[0,2,1,3];Z=[0,1,3,2]
 assert m.comp(X,Z)==m.comp(Z,X) and m.comp(X,Y)!=m.comp(Y,X)
 deck=[2,0,3,1];correct=m.comp(m.comp(deck,X),Y);wrong=m.comp(m.comp(deck,Y),X);assert correct!=wrong
 def tiny(actions):
  D=m.comp(m.inv(actions[0]),actions[1]);v=[int(D[i]==i) for i in range(4)];read=[0,1];means=[];exact=[]
  for t in range(1,5):
   means.append(sum(v[i] for i in read)/2);v=[sum(v[u[i]] for u in actions)/2 for i in range(4)]
   total=0
   for word in itertools.product((0,1),repeat=t):
    l=actions[0][:];r=actions[1][:]
    for j,q in enumerate(word):
     total+=int(l[read[q]]==r[read[q]]) if j==t-1 else 0;l=m.comp(l,actions[q]);r=m.comp(r,actions[q])
   exact.append(total/(2**t))
  assert max(abs(a-b) for a,b in zip(means,exact))<=1e-12
  return means
 # Different explicitly planted action systems, no draws.
 p1=tiny([X,Z]);p2=tiny([I,Z]);assert p1!=p2
 q4=m.selection('screen','Q4');ts=m.selection('confirm','TS4');assert collections.Counter(q['language'] for q in q4)=={'en':8,'fi':8};assert collections.Counter(q['language'] for q in ts)=={'en':8,'fi':8}
 # Q4 FIFO and closed action orbits, all letters, physical model and unequal law.
 stats=[]
 for q in q4:
  key=q['key'];A=len(key['read']);checks=0
  for a in range(A):
   s,c=m.tick(key,m.state(key),a)
   assert s[0][key['quarantine'][3]]==c
   for lag in range(4):
    assert c not in [s[0][r] for r in key['read']]
    s,_=m.tick(key,s,(a+lag)%A);assert s[3]==0
  for a in range(A):
   for b in range(A):checks+=pairtrace(key,[0,a],[A-1,b])
  # closed components, including reader orbit; every action stays in component
  U=key['actions'];seen=set();orbits=[]
  for root in range(83):
   if root in seen:continue
   c={root};stack=[root]
   while stack:
    for u in U:
     j=u[stack[-1]]
     if j not in c:c.add(j);stack.append(j);break
    else:stack.pop()
   seen|=c;orbits.append(c)
  assert all(all(u[i] in c for u in U for i in c) for c in orbits)
  stats.append({'trial':q['trial'],'ordered_unequal_and_shared_tick_checks':checks,'orbits':sorted(map(len,orbits))})
 # Rehearse all main and receipt paths against the already produced deterministic outputs.
 pilot=json.load(open(P+'PILOT.json')); assert pilot['selected_q4']==[m.identifier(q) for q in q4] and pilot['selected_ts4']==[m.identifier(q) for q in ts]
 laws=json.load(open(P+'generated/LAWS.json'));emp=json.load(open(P+'generated/EMPIRICAL.json'));saved=json.load(open(P+'VALIDATION.json'));assert saved['saved_lag_score_discrepancies']==0 and saved['selected_messages_physically_replayed']==288
 for model,records in [('Q4',q4),('TS4',ts)]:
  assert [m.identifier(q) for q in records]==[x['identity'] for x in laws[model.lower()]]
  assert len(emp[model]['rows'])==({'Q4':128,'TS4':256}[model])
  for r in emp[model]['rows']:assert sum(r['bins'][:4])==r['S2'] and (sum(r['bins'][:2])/r['S2'] if r['S2'] else None)==r['E8']
 # Explicit finite binary and independent scatter rehearsals, 2 keys/model.
 for q in q4[:2]+ts[:2]:m.binary(q['key'],True)
 # Prior auth and original source pins, no source loading.
 protocol=json.load(open(m.P+'protocol.json'));assert m.sha(m.P+'protocol.json')==open(m.P+'protocol.sha256').read().strip()
 for name in ['encoders.cjs','worker.cjs','HAND_TS4.json']:
  pin=next(x for x in protocol['pins'] if x['path']==m.P+name);assert m.sha(m.P+name)==pin['sha256']
 for name,h in pilot['authenticated'].items():assert m.sha(m.P+'generated/'+name)==h
 out={'prior_replay_disclosure':'Original selected inputs and results were already exposed. This is a deterministic rerun, not a blind independent test or fresh draw.', 'hand_ts4_all_states_pass':True,'reachable_projection_witness':states,'guard_witness':{'prior_face_none':ca,'prior_face_one':cb,'guard_counts':guard_counts},'reverse_composition':{'correct':correct,'reversed':wrong},'commuting_and_noncommuting':True,'tiny_mechanism_profiles':[p1,p2],'tiny_paths_exact':True,'selected_fifo_orbits_delta_checks':stats,'receipt_and_profile_paths_rehearsed':True,'binary_two_keys_per_model_all_words':True,'input_authentication_pass':True}
 m.dump('REHEARSAL.json',out);m.stamp('expanded deterministic capability rehearsal complete')
if __name__=='__main__':main()
