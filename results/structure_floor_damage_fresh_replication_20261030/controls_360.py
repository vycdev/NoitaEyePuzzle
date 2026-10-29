import copy,random,json,hashlib
from pathlib import Path
import run_360 as R
import damage as D
R.clock('artificial rehearsal start')
def rejects(fn):
 try:fn()
 except (AssertionError,KeyError,ValueError,IndexError):return
 raise AssertionError('mutation accepted')
def det(s,tag):return R.node_detect([s],tag)[0]
def carrier(a,b):return [a,b]+[[60+i] for i in range(7)]
def pair(n,strength,equal=0,shift=0):
 a=list(range(n-strength))+list(range(strength))
 mapping={x:(x if 10<=x<10+equal else (x+30)%83) for x in set(a)}
 b=[mapping[x] for x in a]
 if shift>0:b=[82]*shift+b
 if shift<0:a=[82]*(-shift)+a
 return carrier(a,b)
def has(z,length,offset=0):return any(h['i']==0 and h['j']==1 and h['length']==length and h['offset']==offset for h in z['H'])
for n,s,eq,off,want in [(23,3,0,0,False),(24,2,0,0,False),(24,3,0,0,True),(24,3,6,0,True),(24,3,7,0,False),(24,3,0,2,True),(24,3,0,-2,True)]:
 p=pair(n,s,eq,off);a=det(p,'boundary_'+str(n)+'_'+str(s)+'_'+str(eq)+'_'+str(off));b=R.node_detect([p],'boundary_ind_'+str(n)+'_'+str(s)+'_'+str(eq)+'_'+str(off),True)[0]
 assert a==b and has(a,n,off)==want,(n,s,eq,off,want,a)
# Longest prior shared opening is trimmed, and passage reaches shorter right boundary.
a=[0,1,2,3]+[4,5,6,7]*8;b=[0,1,2,3]+[20,21,22,23]*7
p=carrier(a,b);d=det(p,'clip');assert d['cuts'][:2]==[0,4] and any(h['other_start']>=4 and h['other_end']==len(b) for h in d['H']);assert all(D.kernel(p,h) for h in d['H'])
assert R.C.FLOORS==dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
# Exercise the real scorer's threshold comparators at and just above measured values.

# Fixed observation carrier. Expected values frozen in rehearsal after independent recount.
r=random.Random(282000000);base=[]
while len(base)<110:
 v=r.randrange(83)
 if not base or base[-1]!=v:base.append(v)
packet=[]
for i in range(9):packet.append([0,1]+[(v+7*i+2)%83 for v in base[:24]]+[r.randrange(83) for _ in range(86)])
for s in packet:
 for i in range(1,len(s)):
  if s[i]==s[i-1]:s[i]=(s[i]+1)%83
d=det(packet,'abundant');assert len(d['H'])==45
q={'trial':360000001,'language':'en','book':{'id':1},'S':packet,'H':d['H']}
q2={**q,'trial':360000002,'language':'fi'}
q3={**q,'trial':360000009,'language':'en'}
obs=R.produce([q,q2,q3],'carrier');obs=R.read(R.G/'carrier_observations.jsonl');R.verify(obs,[q,q2,q3]);t=R.report(obs,[q,q2,q3],R.G/'carrier_report.md');assert t['pooled']['0/1']['n']==3
assert R.audit(obs,'carrier')['rows']==15
assert any(e['status']=='broken' and not e['final_broken'] for e in obs[14]['log'])

perm=[(x*2+7)%83 for x in range(83)];glob=[[perm[x] for x in row] for row in packet];dg=det(glob,'permuted');assert R.score(packet,d['H'])==R.score(glob,dg['H'])
gq={**q,'trial':360000010,'S':glob,'H':dg['H']};go=R.produce([gq],'bijection');gt=R.report(R.read(R.G/'bijection_observations.jsonl'),[gq],R.G/'bijection_report.md')
assert all(gt['pooled']['0/1']['floors'][k]['hit']==int(basev0) for k,basev0 in [(k,obs[0]['score']['joint'] if k=='joint' else obs[0]['score']['hits'][k]) for k in R.KEYS])
basev=obs[0];damaged=obs[3];assert (len(damaged['H']),len(damaged['broken_original']),damaged['score']['noncommuting'])==(20,40,52)
assert t['pooled']['0/1']['floors']['noncommuting']['hit']>t['pooled']['1/2']['floors']['noncommuting']['hit']
# The actual scorer applies each boundary and the zero-conflict condition.
original=R.C.FLOORS.copy()
for key in R.C.FLOORS:
 value=basev['score'][key]
 if value==0:continue
 R.C.FLOORS[key]=value;z=R.score(packet,d['H']);assert z['hits'][key]
 R.C.FLOORS[key]=value+1;z=R.score(packet,d['H']);assert not z['hits'][key]
 R.C.FLOORS[key]=original[key]
assert R.C.FLOORS==original
# Three inconsistent full maps give triangle conflicts despite agreement support.
s=[[i for i in range(26)] for _ in range(9)]
def edge(i,j,delta):return dict(i=i,j=j,start=0,end=26,other_start=0,other_end=26,offset=0,length=26,arrows=[[k,(k+delta)%83] for k in range(83)])
h=[edge(0,1,1),edge(1,2,1),edge(0,2,0)]
z=R.score(s,h);assert z['triangle_failures']>0 and z['hits']['triangle_agreements'] is False

cert=R.certificates(basev);assert R.checkcert(basev,cert) and cert['closure_witnesses'] and cert['noncommuting_witnesses']
bad=copy.deepcopy(cert);bad['closure_witnesses'][0]['interval'][0]+=1;rejects(lambda:R.checkcert(basev,bad))
bad=copy.deepcopy(cert);bad['noncommuting_witnesses'][0][3]=bad['noncommuting_witnesses'][0][4];rejects(lambda:R.checkcert(basev,bad))
for variant in ('missing','duplicate','quota','protected','seed','score'):
 bad=copy.deepcopy(obs);packets=copy.deepcopy([q,q2,q3])
 if variant=='missing':bad.pop()
 if variant=='duplicate':bad.append(copy.deepcopy(bad[0]))
 if variant=='quota':bad[1]['selected']+=1
 if variant=='protected':bad[1]['S'][1][0]=(bad[1]['S'][1][0]+1)%83
 if variant=='seed':packets[0]['S'][0][-1]=(packets[0]['S'][0][-1]+1)%83
 if variant=='score':bad[0]['score']['passages']+=1
 # Recompute the transport hash after mutation; semantic verification must still reject.
 envelope={'data':bad,'sha256':hashlib.sha256(json.dumps(bad,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
 rejects(lambda:R.report(envelope['data'],packets,R.G/'bad_report.md'))
# No catalogue and overlap checks use nine-body carriers.
empty=[[i] for i in range(9)];assert not det(empty,'empty')['H'] and D.damage(empty,[],1,(3,4))[1]==[]
x=[[1,2,1,3],[4,5,4,6]]+[[30+i] for i in range(7)];h={'i':0,'j':1,'start':0,'end':4,'other_start':0,'other_end':4,'length':4};_,logs,_=D.damage(x,[h,h],1,(1,1));assert [v['status'] for v in logs]==['broken','already_broken']
receipt={'status':'PASS','boundary_23_24_strength_2_3_equality_tie_offsets':'PASS','opening_and_right_clip':'PASS','empty_catalogue_overlap_and_restoration':'PASS','global_bijection_all_scores':'PASS','input_mutations_rejected':['missing','duplicate','quota','protected','seed','score'],'certificates_mutated_rejected':['closure','noncommuting'],'abundant':{'original_passages':len(d['H']),'half_passages':len(damaged['H']),'half_broken':len(damaged['broken_original']),'original_score':basev['score'],'half_score':damaged['score']},'actual_reducer_and_report':'PASS','independent_detector_graph_rows':15}
R.dump(R.O/'CONTROLS_360.json',receipt);R.clock('artificial rehearsal checkpoint');print(json.dumps(receipt),flush=True)
