from study756 import *
LABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','RETURNS_ONLY','NONE']
def state():
 p=P/'CONTROL_LEDGER.json';x=load(p);s=load(P/'CONTROL_STATE_SEAL.json');assert s['ledger_sha256']==sha(p)and s['repairs_sha256']==sha(P/'REPAIRS.json');assert x['repairs']==load(P/'REPAIRS.json')
 assert x['catalog_sha256']==sha(P/'CATALOG.json');return x
def seal(**changes):
 x=load(P/'CONTROL_LEDGER.json');x.update(changes);x['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',x);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json'),repairs_sha256=sha(P/'REPAIRS.json')))
def decision(s,d):
 r=s['repairs']
 if not s['controls_pass']or len(r['wrong_value_logic'])>2 or len(r['postblock_no_value'])>2 or len(r['formatting'])>3:return'FAILED_CONTROL'
 if not s['complete']:return'INCOMPLETE'
 if s['instrument_pass']is False:return'INSTRUMENT_WEAK'
 if not s['eligible']:return'NO_ELIGIBLE_ARM'
 if s['killed']:return'KILLED'
 if d['null_count']>=1 and d['vs_null']>=.01:return'NULL_REACHES'
 if not s['powered']:return'UNPOWERED_COHORT'
 above=all(d[f]<.01 for f in('vs_K0','vs_R_6_3','vs_null'))
 shape=d['bin2']>d['bin1'];other=d['T_inside']and shape and abs(d['E8']-.227)<=.10 and d['Omega_status']!='OUT'
 if above and other:return'CANDIDATE'
 if above:return'PARTIAL'
 if 45<=d['S2']<=95 and shape:return'RETURNS_ONLY'
 return'NONE'
def primitives(rows,arm):
 a=[r for r in rows if r['id']==arm];nn=[r for r in rows if r['id']==arm+'_NULL'];cm=[r for r in a if r['CM']]
 d=dict(null_count=sum(r['CM']for r in nn),vs_null=paired(a,nn)['p']if nn else 1,**{'vs_'+b:paired(a,[r for r in rows if r['id']==b])['p']for b in('K0','R_6_3')})
 d.update(S2=statistics.median(r['S2']for r in a),E8=statistics.median(r['E8']for r in a),bin1=statistics.median(sum(r['lag'][:4])for r in a),bin2=statistics.median(sum(r['lag'][4:8])for r in a),T_inside=bool(cm)and all(np.quantile([r[f]for r in cm],.025)<=t<=np.quantile([r[f]for r in cm],.975)for f,t in zip(('R','J','M'),(363,111,252))))
 om=[r['Omega']for r in a if r['Omega']is not None];lo=(sum(x<60/132 for x in om)+.5*sum(x==60/132 for x in om))/len(om)if om else 0;d['Omega_placement']=min(1.,2*min(lo,1-lo));d['Omega_status']='OUT'if d['Omega_placement']<=.02 else'IN';return d

def finalizer(rows,arm=None,s=None,expected=None,fixture=False):
 s=state()if s is None else s
 v=validate(rows,expected,None if fixture else s.get('cohort'))if rows else dict(status='NOT_APPLICABLE_EMPTY_MENU',rows=0)
 d=primitives(rows,arm)if arm is not None else dict(scope='NOT_APPLICABLE_EMPTY_MENU',selected_arms=[])
 return dict(label=decision(s,d),state=s,tests=d,validation=v)
def render(z):return z['label']+'\n'+json.dumps(z['tests'],sort_keys=True)+'\n'

def rehearse():
 # Serialized sufficient primitives exercise the exact production decision consumer.
 s=dict(controls_pass=True,complete=True,instrument_pass=True,eligible=True,killed=False,powered=True,repairs=dict(wrong_value_logic=[],postblock_no_value=[],formatting=[]))
 base=dict(null_count=0,vs_null=1,vs_K0=1,vs_R_6_3=1,S2=20,E8=.227,bin1=4,bin2=10,T_inside=True,Omega_status='IN')
 cases=[('FAILED_CONTROL',dict(controls_pass=False),{}),('INCOMPLETE',dict(complete=False),{}),('INSTRUMENT_WEAK',dict(instrument_pass=False),{}),('NO_ELIGIBLE_ARM',dict(eligible=False),{}),('KILLED',dict(killed=True),{}),('NULL_REACHES',{},dict(null_count=1)),('UNPOWERED_COHORT',dict(powered=False),{}),('CANDIDATE',{},dict(vs_null=.001,vs_K0=.001,vs_R_6_3=.001)),('PARTIAL',{},dict(vs_null=.001,vs_K0=.001,vs_R_6_3=.001,T_inside=False)),('RETURNS_ONLY',{},dict(S2=66)),('NONE',{}, {})];out=[]
 for want,ch,dd in cases:
  ss,dc=json.loads(json.dumps([dict(s,**ch),dict(base,**dd)]));got=decision(ss,dc);assert got==want;z=dict(label=got,tests=dc);assert render(z).startswith(want+'\n');out.append(dict(wanted=want,actual=got,renderer_sha256=objsha(render(z))))
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',branches=out,order=LABELS,scope='Serialized sufficient primitives; full measurement-row adapter rehearsal required at Stage4 if menu nonempty.'))
 return out
