from reduce751 import *
import copy

def fixture_rows(counts=None,totals=None,js=None,n=1024,low=True):
 counts=counts or {'K0':32,'SWAP_CROSS_025':60,'SHUFFLE_LEAK_020':68,'K0_LOW':55,'R_6_3':180};totals=totals or {};js=js or {};rs=[]
 for t in range(n):
  for arm in ARMS:
   if arm=='K0_LOW' and not low:continue
   yes=t<counts[arm];J=60+js.get(arm,0);r=dict(trial=751090000+t,id=arm,language='en' if t%2==0 else 'fi',control=False,S2=66,E8=.25,R=363,J=J,M=363-J,sizes=[2]*J,occupancy=[4/144,11/144,17/288,34/576,17/1152],hits={f:yes for f in FLOORS},joint=yes,b=110.904,total=totals.get(arm,220 if arm=='K0' else 140),total64=564,removed_total=120,removed_total64=546,Omega=5/11,O=60,V=72,C5=yes,raw=[12]*11+[0]*52,runs13=False,Lmax=3,mean_class=363/J,classes_above5=0)
   # raw is not consumed by fixture tables; O/V and frozen Omega are the intended card.
   r.pop('raw');r.update(events(r));rs.append(r)
 return rs

def serialized_final(rs,state):
 p=G/'control_rows.jsonl';p.write_text(''.join(canon(r)+'\n' for r in rs));reloaded=[json.loads(l) for l in open(p)];assert reloaded==rs
 z=complete_tables(reloaded);sp=G/'fixture_state.json';sp.write_text(canon(state));out=finalizer(z,json.loads(sp.read_text()));render=renderer(z,out);assert render==renderer(json.loads(canon(z)),json.loads(canon(out)));return z,out

def controls():
 clock('stage1_consumer_controls_start');state=dict(controls_done=True,logic_repairs=0,complete=True,numeric_fault=False,instrument=True,powered=True,two_sided_run=True);base=fixture_rows();cases=[]
 def check(name,rs,st,expected):
  z,o=serialized_final(rs,st);from deliver751 import stat_table;detail=stat_table(z);assert detail==stat_table(json.loads(canon(z)));assert o==expected,(name,o,expected);cases.append(dict(name=name,labels=o,serialized_rows=len(rs),row_hash=digest(rs),renderer_hash=hashlib.sha256(renderer(z,o).encode()).hexdigest()))
 normal={'replication':'FLAT_REPLICATES','natural':'LOW_HOLDS','two_sided':'B15_CONTEXT'}
 check('flat_and_low',base,state,normal)
 for field,val,label in [('controls_done',False,'FAILED_CONTROL'),('logic_repairs',3,'FAILED_CONTROL'),('complete',False,'INCOMPLETE'),('numeric_fault',True,'NUMERIC_FAULT'),('instrument',False,'INSTRUMENT_WEAK'),('powered',False,'UNPOWERED')]:
  s=state|{field:val};expected=normal|{'replication':label}
  if label in ['FAILED_CONTROL','INCOMPLETE']:expected.update(natural='NOT_RUN',two_sided='NOT_RUN')
  check(label,base,s,expected)
 check('partial',fixture_rows(totals={'SWAP_CROSS_025':151}),state,normal|{'replication':'FLAT_PARTIAL'})
 check('fails',fixture_rows(totals={'SWAP_CROSS_025':151,'SHUFFLE_LEAK_020':151}),state,normal|{'replication':'FLAT_FAILS_FRESH'})
 check('low_level',fixture_rows(totals={'K0_LOW':151}),state,normal|{'natural':'LOW_LEVEL_MISSES'})
 check('low_loses',fixture_rows(js={'K0_LOW':-6}),state,normal|{'natural':'LOW_LOSES'})
 check('no_low',fixture_rows(low=False),state,normal|{'natural':'NOT_RUN'})
 check('no_two',base,state|{'two_sided_run':False},normal|{'two_sided':'NOT_RUN'})
 # Two-sided branches are exercised with actual serialized event rows, not mocked p-values.
 for name,counts,expected in [
  ('B15_K0',{'K0':200,'SWAP_CROSS_025':40,'SHUFFLE_LEAK_020':60,'K0_LOW':50,'R_6_3':20},'B15_K0'),
  ('B15_FLAT',{'K0':20,'SWAP_CROSS_025':80,'SHUFFLE_LEAK_020':60,'K0_LOW':70,'R_6_3':40},'B15_FLAT'),
  ('B15_MIXED',{'K0':40,'SWAP_CROSS_025':40,'SHUFFLE_LEAK_020':40,'K0_LOW':40,'R_6_3':40},'B15_MIXED')]:
  rs=fixture_rows(counts=counts);z,o=serialized_final(rs,state);assert o['two_sided']==expected;cases.append(dict(name=name,labels=o,serialized_rows=len(rs),row_hash=digest(rs),renderer_hash=digest(renderer(z,o))))
 # Actual faulty consumers, on boundary witnesses.
 r=fixture_rows(n=2)[0];r['b']=130.0;truth=events(r)['C5B15'];wrong=r['C5'] and r['b']>=110.904;assert truth!=wrong
 r['b']=110.904+15;assert abs(r['b']-110.904)==15;assert events(r)['C5B15'] and not (r['C5'] and abs(r['b']-110.904)<15)
 r['S2']=45;assert events(r)['C5'] and not(r['joint'] and 45<r['S2']<=95 and r['occupancy'][0]<=6/144 and r['occupancy'][1]>=8/144)
 # Wrong total routine concatenates bodies and introduces extra pairs across their boundary.
 toy=[[0,1,2],[0,1,2]];within=sum(s[t]==s[t+g] for s in toy for g in range(2,13) for t in range(max(0,len(s)-g)));flat=sum(toy,[]);across=sum(flat[t]==flat[t+g] for g in range(2,13) for t in range(max(0,len(flat)-g)));assert within==0 and across==3
 # Wrong K0_LOW consumer conditions on observed prose instead of prediction.
 witness={'predicted_total':149.0,'realized_total':180};assert (witness['predicted_total']<150)!=(witness['realized_total']<150)
 # Wrong unpaired hold bound: same marginals, two possible discordance couplings.
 a=[1]*60+[0]*964;b_nested=[1]*38+[0]*986;b_disjoint=[0]*60+[1]*38+[0]*926
 h1=hold(a,b_nested);h2=hold(a,b_disjoint);assert abs(h1-h2)>.001
 def wrong_marginal_hold(a,b):
  pa=sum(a)/len(a);pb=sum(b)/len(b);return pa-pb-1.6448536269514722*math.sqrt(pa*(1-pa)/len(a)+pb*(1-pb)/len(b))
 identical=[1]*205+[0]*819;other=[0]*205+[1]*205+[0]*614
 assert hold(identical,identical)>=-.02 and wrong_marginal_hold(identical,identical)<-.02
 assert wrong_marginal_hold(identical,identical)==wrong_marginal_hold(identical,other)
 # Whole-cohort validator checks block/role/seed identity carried separately from the display arm.
 rows=[dict(trial=1,id=a,key_hash=None,source_hash=None,role_seal=digest([1,a,None,None])) for a in ARMS]
 def adapter(v):
  assert [r['id'] for r in v]==ARMS
  return validate_identity(v)
 adapter(rows);bad=copy.deepcopy(rows);bad[1]['id'],bad[2]['id']=bad[2]['id'],bad[1]['id']
 try:adapter(bad);raise RuntimeError('arm swap escaped')
 except AssertionError:pass
 # Every small paired exact tail and interval endpoint is independently enumerated.
 for n in range(21):
  for w in range(n+1):assert abs(paired_tail(w,n-w)-sum(math.comb(n,k) for k in range(w,n+1))/2**n)<1e-14
 assert interval(0,10)[0]==0 and interval(10,10)[1]==1
 assert not (45<=44<=95) and 45<=45<=95 and 45<=95<=95 and not(45<=96<=95)
 save('CONSUMER_CONTROLS.json',dict(status='DONE',cases=cases,real_faulty_consumers=['one-sided b for two-sided gate','B15 exclusive at15','cross-body total','LOW filtered on realized total','marginal instead of paired hold','S2 exclusive45','arm swapped within block'],paired_hold_coupling_witness=[h1,h2],exact_tail_cells=231))
 # Graph UF/BFS equivalence over every5-node undirected graph embedded in full1027-node space.
 for bits in range(1024):
  H=[]
  for e,(i,j) in enumerate(itertools.combinations(range(5),2)):
   if bits>>e&1:H.append({'i':0,'j':0,'start':i,'other_start':j,'length':1})
  assert graph(H)==graph(H,True)
 save('GRAPH_CONTROLS.json',{'status':'DONE','exhaustive_five_node_graphs':1024,'singletons_retained':True})
 clock('stage1_consumer_controls_complete')
if __name__=='__main__':controls()
