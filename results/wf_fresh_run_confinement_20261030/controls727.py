"""Prospective consumer controls, including actual legal-trial mutants before pilot."""
from runtime727 import *
import copy,inspect,math,collections
import measure727 as M
from physical727 import physical,codec,inverse_codec,null_check
from slow727 import audit,return_audit,discover
from report727 import cp,quantile,validate,render,reports,book_identity
from rebuild727 import rebuild,markdown
receipts=[]
def caught(name,expected,actual):
 assert actual!=expected,(name,expected,actual)
 receipts.append(dict(consumer=name,expected=expected,faulty=actual,status='REJECTED'))
def mutant(fn,old,new):
 s=inspect.getsource(fn);assert old in s;ns=dict(fn.__globals__);exec(s.replace(old,new),ns);return ns[fn.__name__]
def base():
 f=dict(passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0);r=dict(hits=[0]*64,opportunities=[36]*64);r['hits'][0]=6;r['hits'][4]=8;r['hits'][8]=31;g=dict(R=363,J=111,M=252);return f,r,g
clock('controls_before')
f,r,g=base();z=M.qualify(f,r,g);assert all(z[k] for k in ('joint','corner','Q','E'))
for key,cut in M.FLOORS.items():
 q=f.copy();q[key]=cut-1;assert not M.qualify(q,r,g)['joint']
 wrong=mutant(M.qualify,"f[k]>=v",f"(True if k=='{key}' else f[k]>=v)");caught('five_floor_'+key,False,wrong(q,r,g)['joint'])
for key,val in [('closure_status','UNKNOWN'),('triangle_failures',1),('doubles',1)]:
 q=f.copy();q[key]=val;assert not M.qualify(q,r,g)['joint']
 wrong=mutant(M.qualify,"f['closure_status']!='UNKNOWN'","True") if key=='closure_status' else mutant(M.qualify,f"f['{key}']==0",'True')
 caught(key,False,wrong(q,r,g)['joint'])
q=f.copy();q['extras']=12;caught('joint_OR',False,mutant(M.qualify,'all(flags.values())','any(flags.values())')(q,r,g)['joint'])
for boundary in (45,95):
 q=copy.deepcopy(r);q['hits'][8]=boundary-14;assert M.qualify(f,q,g)['corner']
for boundary in (44,96):
 q=copy.deepcopy(r);q['hits'][8]=boundary-14;assert not M.qualify(f,q,g)['corner']
q=copy.deepcopy(r);q['hits'][0]=7;assert not M.qualify(f,q,g)['corner'];caught('corner_OR',False,mutant(M.qualify,'joint and 45<=s2<=95','joint or 45<=s2<=95')(f,q,g)['corner'])
q=copy.deepcopy(r);q['opportunities'][0]-=1;assert not M.qualify(f,q,g)['corner'];caught('corner_fixed_denominator',False,mutant(M.qualify,"sum(r['opportunities'][a:b])","144")(f,q,g)['corner'])
for key in ('R','J','M'):
 gg=g.copy();gg[key]-=1;assert not M.qualify(f,r,gg)['Q'];wrong=mutant(M.qualify,"g['R']>=363 and g['J']>=111 and g['M']>=252","g['R']>=363 or g['J']>=111 or g['M']>=252");caught('Q_OR_'+key,False,wrong(f,r,gg)['Q'])
empty=dict(hits=[0]*64,opportunities=[36]*64);assert M.qualify(f,empty,g)['Q'] and not M.qualify(f,empty,g)['E'];caught('E_OR',False,mutant(M.qualify,'E=Q and corner','E=Q or corner')(f,empty,g)['E'])
noopp=dict(hits=[0]*64,opportunities=[0]*64);assert not M.qualify(f,noopp,g)['corner'] and M.qualify(f,noopp,g)['E8'] is None
assert M.passage_ok(24,21,6)
for args in ((23,20,5),(24,22,6),(24,21,7)):assert not M.passage_ok(*args)
for name,old,new,args in [('length','length>=24','length>=23',(23,20,5)),('strength','length-distinct>=3','length-distinct>=2',(24,22,6)),('equality','4*literal<=length','4*literal<=length+4',(24,21,7))]:caught('passage_floor_'+name,False,mutant(M.passage_ok,old,new)(*args))
H=[dict(i=0,j=1,start=0,other_start=0,length=1),dict(i=1,j=2,start=0,other_start=0,length=1),dict(i=0,j=1,start=1,other_start=1,length=1)];assert M.graph(H)==dict(R=5,J=2,M=3,component_sizes={'2':1,'3':1});caught('graph_role_join',5,mutant(M.graph,"h['other_start']+k","h['other_start']+k+1")(H)['R'])
S=[[0,1,2,4,5,6],[0,1,3,4,8,6]];t=M.returns(S);assert t['hits'][:3]==[1,0,1] and t['risk'][:3]==[1,0,0] and t['first'][:3]==[1,0,0];return_audit(S,t)
for S in ([[0,1],[2,1]],[[0,1],[0,1]]):assert sum(M.returns(S)['opportunities'])==0
nr=M.returns([[0,1,2,3],[0,4,5,6]]);assert nr['risk'][:2]==[1,1] and sum(nr['first'])==0
# Coherent synthetic runs: one13 pair, two13 pairs, and an unrelated4-run.
def run_fixture(two=False,rest4=False,late=False):
 S=[[1000*i+t for t in range(90)] for i in range(9)]
 for s in S:s[0]=9999
 start=66 if late else 2
 for t in range(start,start+13):S[1][t]=S[0][t]
 if two:
  for t in range(2,15):S[3][t]=S[2][t]
 if rest4:
  for t in range(30,34):S[3][t]=S[2][t]
 return S
for two,rest4,want in ((False,False,True),(True,False,False),(False,True,False)):
 S=run_fixture(two,rest4);q=M.returns(S);return_audit(S,q);assert q['primary']['confined13']==want
 if two:caught('pair_selection_first_only',False,len(q['primary']['pairs_ge13'][:1])==1)
 if rest4:caught('confinement_ignores_restLmax4',False,q['primary']['n_ge13']==1)
q=M.returns(run_fixture(late=True));return_audit(run_fixture(late=True),q);assert q['full_body']['run13'] and not q['primary']['run13'];caught('run_horizon_full_instead64',False,q['full_body']['run13'])
# Boundary-clipped run lag60..72 has primary length5, full13.
S=run_fixture(late=True)
for t in range(66,79):S[1][t]=1000+t
for t in range(61,74):S[1][t]=S[0][t]
q=M.returns(S);return_audit(S,q);assert q['primary']['dominant_max']==5 and q['full_body']['dominant_max']==13 # fork1 =>lag60 start61; lags1..64 end66exclusive
# Fork1: lagwindow indices2..65 inclusive;5 clipped equal positions61..65.
assert q['primary']['dominant_max']==5
# Inclusive8threshold, no13run.
S=run_fixture()
for index in range(10,15):S[1][index]=1000+index
z=M.returns(S);return_audit(S,z);assert z['primary']['run8'] and z['primary']['confined8'] and not z['primary']['run13']
# Exact interval and nearest-rank edge controls, including ties.
assert cp(0,0) is None and abs(cp(0,10)[1]-(1-.025**.1))<1e-12 and abs(cp(10,10)[0]-.025**.1)<1e-12
caught('interval_one_sided_instead_two',cp(0,10)[1],1-.05**.1)
assert quantile([0]*50+[1]*1950,.025)==0 and quantile([0]*50+[1]*1950,.975)==1
caught('nearest_rank_endpoint_tie',0,sorted([0]*50+[1]*1950)[math.floor((2000-1)*.025)+1])
# Genuine mutations of the literal discovery consumer, exercised through discovery itself.
def literal_variant(changes):
 source=inspect.getsource(discover);ns=dict(discover.__globals__)
 for before,after in changes:
  assert before in source;source=source.replace(before,after)
 exec(source,ns);return ns['discover']
def strip(n,distinct,identity=()):
 a=list(range(distinct))+list(range(n-distinct));return [a,[x if x in identity else x+30 for x in a]]
accepted=strip(24,21,(1,2,3,4));assert any(h['length']==24 and h['strength']==3 and h['literal_equalities']==6 for h in discover(accepted))
for label,fixture,changes in [
 ('length23',strip(23,20),[('upper-23','upper-22'),('y-x>=24','y-x>=23')]),
 ('strength2',strip(24,22),[('y-x-len(f)>=3','y-x-len(f)>=2')]),
 ('literal7',strip(24,21,(2,3,4,5,6,7)),[('4*same<=y-x','4*same<=y-x+4')])]:
 expected=discover(fixture);assert not expected,(label,expected)
 wrong=literal_variant(changes)(fixture);assert wrong,(label,'faulty literal consumer did not accept')
 caught('ACTUAL_literal_discovery_'+label,0,len(wrong))
# Actual run consumer, pair-selection consumer, interval and endpoint mutations.
late=run_fixture(late=True);correct=M.returns(late);bad=mutant(M.returns,"min(z['end'],fork+65)","z['end']")(late);caught('ACTUAL_run_horizon',correct['primary']['run13'],bad['primary']['run13'])
for label,fixture in [('two13',run_fixture(two=True)),('rest4',run_fixture(rest4=True))]:
 pr=M.returns(fixture)['pairs'];bad=mutant(M.confinement,"def confinement(pairs,field):","def confinement(pairs,field):\n pairs=pairs[:1]")(pr,'primary_max');caught('ACTUAL_pair_selection_'+label,False,bad['confined13'])
caught('ACTUAL_exact_interval',cp(0,10),mutant(cp,'beta.ppf(.975','beta.ppf(.95')(0,10))
caught('ACTUAL_nearest_rank_tie',0,mutant(quantile,'math.ceil(p*len(v))-1','min(len(v)-1,math.ceil(p*len(v)))')([0]*50+[1]*1950,.025))

b1=dict(language='en',book=dict(id=1342,language='en',start=17));b2=dict(language='en',book=dict(id=1342,language='en',start=999));assert book_identity(b1)==book_identity(b2)
caught('ACTUAL_book_identity_excludes_window_start',True,(lambda a,b:a['book']==b['book'])(b1,b2))
clock('analytic_controls_checkpoint')
# Actual legal-trial paths, excluded namespace; all4roles, never reused in pilot/main.
p=G/'control_packets.jsonl'
if not p.exists():run([dict(trial=t,null=True,stage='control') for t in A['control']],p)
packets=read(p);rows=[];parents={};slow_seconds=0
for packet in packets:
 assert packet.get('status')!='CAP','external null cap in tiny legal control; preserve and report'
 row=M.score(packet);audit(packet,row);rows.append(row)
 if packet['id']=='WF11':
  capped=M.floors(packet['S'],packet['H'],cap=0);assert capped['closure_status']=='UNKNOWN';receipts.append(dict(consumer='ACTUAL_closure_cap',expected='UNKNOWN',status='PASS'))
 if '_NULL' not in packet['id']:
  physical(packet,second=True);parents[packet['trial'],packet['id']]=packet
  k=packet['key'];first,deck=codec(k,packet['pt'][0]);wrong=codec(k,packet['pt'][1],reset=deck)[0];caught('native_reset_'+packet['id']+'_'+str(packet['trial']),packet['S'][1],wrong)
  caught('action_orientation_'+packet['id']+'_'+str(packet['trial']),packet['S'][0],codec(k,packet['pt'][0],wrong=True)[0])
  doubled=copy.deepcopy(packet);doubled['S'][0][1]=doubled['S'][0][0]
  try:physical(doubled)
  except AssertionError:receipts.append(dict(consumer='codec_no_double',expected='reject',status='REJECTED'))
  else:raise AssertionError('doubled packet not rejected')
 else:null_check(parents[packet['trial'],packet['id'][:-5]],packet)
 # Actual consumers mutated on each legal carrier.
 correct=M.returns(packet['S']);badlag=mutant(M.returns,'k=lag-1;v=a[fork+lag]==b[fork+lag]','k=lag-1;v=a[fork+lag-1]==b[fork+lag-1]')(packet['S']);caught('legal_wrong_lag_'+packet['id'],correct['hits'],badlag['hits'])
 badlag2=mutant(M.returns,'k=lag-1;v=a[fork+lag]==b[fork+lag]','k=lag-1;v=a[min(len(a),len(b))-1] == b[min(len(a),len(b))-1] if fork+lag+1>=min(len(a),len(b)) else a[fork+lag+1]==b[fork+lag+1]')(packet['S']);caught('legal_wrong_lag2_'+packet['id'],correct['hits'],badlag2['hits'])
 def include_opening(S):return [sum(s[t]==z[t] for s,z in __import__('itertools').combinations(S,2) if t<min(len(s),len(z))) for t in range(64)]
 caught('legal_opening_included_'+packet['id'],correct['hits'],include_opening(packet['S']))
 caught('legal_wrong_denominator_'+packet['id'],sum(correct['hits'][32:64])/sum(correct['opportunities'][32:64]),sum(correct['hits'][32:64])/(36*64))
P=dict(main=A['control'],null_subset=A['control'],bootstrap_seed=727050000);validate(rows,P)
for label,change in [('role_order',lambda z:z.__setitem__(slice(0,2),z[1::-1])),('missing',lambda z:z.pop()),('duplicate',lambda z:z.__setitem__(1,z[0])),('wrong_trial',lambda z:z[0].__setitem__('trial',z[0]['trial']+9)),('wrong_arm',lambda z:z[0].__setitem__('id','K0'))]:
 v=copy.deepcopy(rows);change(v)
 try:validate(v,P)
 except AssertionError:receipts.append(dict(consumer='legal_join_'+label,status='REJECTED',expected='reject'))
 else:raise AssertionError(label)
wrong=dict(P,null_subset=[])
try:validate(rows,wrong)
except AssertionError:receipts.append(dict(consumer='null_pair_selection',status='REJECTED',expected='reject'))
else:raise AssertionError('wrong subset')
# Legal report path and caps/empty corners through independent consumers.
t=time.monotonic();z=reports(rows,P,draws=20);other=rebuild(rows,P,B=20);assert z==other and render(z)==markdown(other)
caprows=copy.deepcopy(rows);caprows[1]={k:caprows[1][k] for k in ('trial','id','language','book','status')};caprows[1]['status']='CAP'
zz=reports(caprows,P,draws=20);oo=rebuild(caprows,P,B=20);assert zz==oo and render(zz)==markdown(oo)
s=zz['summaries']['WF11_NULL/all/all'];assert s['allocated']==2 and s['capped']==1
emptyrows=copy.deepcopy(rows)
for v in emptyrows:v['corner']=False;v['E']=False
assert reports(emptyrows,P,draws=20)==rebuild(emptyrows,P,B=20)
# Real renderer mutation must produce a different document, not a detached fake renderer.
caught('real_Markdown_renderer',markdown(z),mutant(render,"'p_run13','p_confined13'","'p_run8','p_confined8'")(z)) if any(q['p_run8']!=q['p_run13'] for q in rows) else None
save(D/'CONTROLS.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_pilot=True,legal_blocks=A['control'],legal_carriers=len(rows),physical_originals=4,slow_audits=len(rows),consumer_rejections=receipts,fault_rejection_count=sum(x['status']=='REJECTED' for x in receipts),report_seconds=time.monotonic()-t,edges=['UNKNOWN','conflicts','doubles','noopening','nofork','noreturn','emptycorners','caps','inclusivefloorandcornerandQ','lag65','clippedboundary','endpointties'],native='perbody reset controls; no game/native APIs'))
save(G/'control_rows.json',rows);clock('controls_checkpoint');print('PASS prospective controls',sum(x['status']=='REJECTED' for x in receipts),'faultyconsumerrejections',len(rows),'legalcarriers',flush=True)
