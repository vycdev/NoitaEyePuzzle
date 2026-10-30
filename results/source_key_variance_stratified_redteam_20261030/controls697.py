"""Exposed real-allocation truth fixtures and mutation controls before pilot/main."""
from base697 import *
import matrix697 as M
import consumer697 as C
import instrument697 as I
from fractions import Fraction as Q
import copy

def jsonl(path,records):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w') as f:
  for r in records:f.write(json.dumps(r,ensure_ascii=False,allow_nan=False)+'\n')
def plant(kind):
 records=[]
 for l in LANGS:
  for i in range(4):
   e=1 if i<2 else -1
   for j in range(32):
    f=1 if j%2==0 else -1
    v={'source':e,'key':f,'interaction':e*f,'mixed':2*e+3*f+5*e*f,'binary_source':(e+1)//2,'binary_key':(f+1)//2,'binary_interaction':(e*f+1)//2,'zero':0,'decimal':Q(1,10),'seventh':Q(1,7),'missing':Q(1,7),'all_missing':0}[kind]
    for a in ARMS:
     x=Q(0) if a=='K0' else Q(v);den=0 if kind=='all_missing' or kind=='missing' and ((i,j,a)==(0,0,'K0') or (i,j,a)==(1,1,'R_6_3')) else x.denominator
     records.append({'language':l,'row':i,'column':j,'arm':a,'J5':float(x),'C5':float(x),'S2':float(x),'E8_numerator':x.numerator,'E8_denominator':den})
 return records

def fixtures():
 f=load(B/'FIXTURE_AUTHENTICATION.json');authentication=[]
 for r in f['pins'][:2]:
  p=ORIGIN/r['path'];bb=p.read_bytes();assert len(bb)==r['bytes'] and sha(bb)==r['sha256'];authentication.append({'path':str(p),'bytes':len(bb),'sha256':sha(bb)})
 desired={(x['language'],x['trial'],x['arm']):x['corner'] for x in f['fixture632_selected']}
 packetfile=ORIGIN/f['pins'][1]['path'];scorefile=ORIGIN/f['pins'][0]['path'];ps={};ss={}
 for p in rows(packetfile):
  k=p['language'],p['trial'],p['id']
  if k in desired and not p['control']:ps[k]=p
 for r in rows(scorefile):
  k=r['language'],r['trial'],r['id']
  if k in desired and not r['control']:ss[k]=r
 assert ps.keys()==ss.keys()==desired.keys();audits=[]
 for key in desired:
  p=ps[key];r=I.measure(p,True);expected=ss[key]
  for name in ['passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','lag_counts','opportunities','bin_opportunities','S2','E8','doubles']:assert r[name]==expected[name],(key,name,r[name],expected[name])
  assert r['J5']==int(expected['joint']);assert r['C5']==int(expected['group_corner'])==desired[key]
  assert r['bin_counts']==expected['counts'];chars=I.physical_packet(p)
  audits.append({'language':key[0],'trial':key[1],'arm':key[2],'expected_corner':desired[key],'own_corner':r['C5'],'characters_each_direction':chars,'passages':len(p['H'])})
 jsonl(G/'controls/authenticated632_packets.jsonl',list(ps.values()))
 save(D/'FIXTURE_AUTHENTICATION.json',{'pins':authentication,'selected':audits,'status':'PASS'})
 return ps

def literal_controls(ps):
 audits=[];g={**I.FLOOR,'max_offsets':0,'closure_status':'EXACT','triangle_failures':0}
 h=[0]*64;o=[36]*64;h[0]=6;h[4]=8;h[8]=31
 def check(label,gg,hh,oo,dd,j,c):
  r=I.decision(gg,hh,oo,dd);assert (r['J5'],r['C5'])==(j,c),(label,r);audits.append({'case':label,'J5':j,'C5':c,'E8':[r['E8_numerator'],r['E8_denominator']]});return r
 check('all_floors_exact_boundaries_S2_45',g,h,o,0,1,1)
 for name in I.FLOOR:
  gg=dict(g);gg[name]-=1;check('below_'+name,gg,h,o,0,0,0)
 for status in ['UNKNOWN']:
  gg=dict(g,closure_status=status);check('closure_UNKNOWN_fails',gg,h,o,0,0,0)
 check('triangle_conflict_fails',dict(g,triangle_failures=1),h,o,0,0,0)
 check('offset_not_a_floor',dict(g,max_offsets=99),h,o,0,1,1)
 for s2 in [44,95,96]:
  hh=list(h);remaining=s2-14
  for index in range(8,32):hh[index]=min(36,remaining);remaining-=hh[index]
  assert remaining==0
  check('S2_'+str(s2),g,hh,o,0,1,int(45<=s2<=95))
 hh=h.copy();hh[0]=7;check('early_just_above',g,hh,o,0,1,0)
 hh=h.copy();hh[4]=7;hh[8]+=1;check('next_just_below',g,hh,o,0,1,0)
 check('one_double',g,h,o,1,1,0)
 for label,sl in [('early_zero',slice(0,4)),('next_zero',slice(4,8))]:
  hh=h.copy();oo=o.copy();hh[sl]=[0]*4;oo[sl]=[0]*4;hh[8]=36;hh[9]=9;check(label,g,hh,oo,0,1,0)
 r=check('zero_S2_undefined_E8',g,[0]*64,o,0,1,0);assert r['E8'] is None and r['E8_denominator']==0
 # A real graph interrupted at node zero must expose UNKNOWN, not certified failure.
 p=next(iter(ps.values()));capped=I.graph(p['S'],p['H'],cap=0);assert capped['closure_status']=='UNKNOWN';audits.append({'case':'actual_graph_node_cap_zero','status':capped['closure_status']})
 # Unequal short bodies ensure opportunities are counted by actual eligible positions.
 bodies=[[1,2,3,4,5],[1,2,9,4],[8,2,3,4,5]];hh,oo=I.lag_arrays(bodies);assert hh==[1]+[0]*63 and oo==[1]+[0]*63
 audits.append({'case':'literal_actual_opportunities','hits':hh,'opportunities':oo})
 return audits

def controls():
 clock('stage2_controls_before');t=time.monotonic();assert os.getpriority(os.PRIO_PROCESS,0)>=10
 ps=fixtures();literal=literal_controls(ps);ix=M.indices();assert ix==load(B/'BOOTSTRAP_INDICES.json')
 allocation=[];caught=[]
 expected={'source':(1,0,0),'key':(0,1,0),'interaction':(0,0,1),'mixed':(4,9,25),'binary_source':(Q(1,4),0,0),'binary_key':(0,Q(1,4),0),'binary_interaction':(0,0,Q(1,4)),'zero':(0,0,0),'decimal':(0,0,0),'seventh':(0,0,0)}
 for kind in [*expected,'missing','all_missing']:
  clock('stage2_'+kind+'_before');rs=plant(kind);folder=G/'controls'/kind;jsonl(folder/'rows.jsonl',rs)
  # Every fixture enters the same full512-row persisted production report paths.
  t0=time.monotonic();z,raw=M.report(list(rows(folder/'rows.jsonl')),folder/'primary',ix,write_raw=False)
  z2,raw2=C.consume(folder/'rows.jsonl',folder/'second',ix,write_raw=False)
  errors=compare(z,z2);errors+=compare(raw,raw2);compare(load(folder/'primary/BOOTSTRAP.json'),load(folder/'second/BOOTSTRAP.json'))
  assert (folder/'primary/TABLES.md').read_bytes()==(folder/'second/TABLES.md').read_bytes()
  for l in LANGS:
   for metric in METRICS:
    d=z['strata'][l][metric][VIEWS[2]]
    if kind in expected:
     for c,v in zip(COMPONENTS[1:],expected[kind]):assert Q(d['full']['exact'][c])==v,(kind,c,d['full']['exact'])
     if not any(expected[kind]):assert d['full']['total']==0 and all(v is None for v in d['full']['fractions'].values())
    elif metric=='E8':
     assert d['full'] is None and d['sensitivity'] is None
     dims=[v['dimensions'] for v in d['rectangles'].values()]
     assert dims==([[4,30],[2,32]] if kind=='missing' else [[4,0],[0,32]]),dims
     if kind=='all_missing':assert all(v['decomposition'] is None for v in d['rectangles'].values())
  # Constant bootstrap selections are required to have exactly zero/undefined.
  constants=0
  for l in LANGS:
   for metric in METRICS:
    for view in VIEWS:
     for draw in raw[l][metric][view]:
      for spec in draw.values():
       v=spec['decomposition']
       if v and v['total']==0:assert all(v[c]==0 for c in COMPONENTS) and all(x is None for x in v['fractions'].values());constants+=1
  allocation.append({'fixture':kind,'rows':512,'draws_per_language':2000,'expected_S_K_I':[str(x) for x in expected[kind]] if kind in expected else None,'seconds':time.monotonic()-t0,'constant_draw_rectangles':constants,'maximum_consumer_error':max(errors,default=0),'tables_sha256':sha((folder/'primary/TABLES.md').read_bytes())})
  del raw,raw2
  clock('stage2_'+kind+'_checkpoint')
 def reject(label,fn):
  try:fn()
  except (AssertionError,ValueError,KeyError,TypeError) as e:caught.append({'fault':label,'detected':True,'exception':str(e)[:400]})
  else:raise AssertionError('SURVIVING_FAULT '+label)
 s=load(MAIN/'sources.json');k=load(MAIN/'keys.json');p=list(rows(MAIN/'packets.jsonl'))
 q=copy.deepcopy(p);q[1]['row'],q[1]['column']=q[1]['column'],q[1]['row'] # choose nonzero coordinate instead
 q=copy.deepcopy(p);q[2]['row'],q[2]['column']=q[2]['column'],q[2]['row'];reject('index_transposition_real_packets',lambda:legal(s,k,q))
 q=copy.deepcopy(p);q[0]['key']=q[2]['key'];reject('cell_specific_regenerated_key',lambda:legal(s,k,q))
 q=copy.deepcopy(p);q[0]['pt']=q[64]['pt'];reject('cell_specific_regenerated_source',lambda:legal(s,k,q))
 ss=copy.deepcopy(s);ss[0]['source']['alphabet']=ALPHABETS['fi'];reject('off_law_alphabet',lambda:legal(ss,k,p))
 q=copy.deepcopy(p);q[1]['core_hash']=q[3]['core_hash'];reject('paired_core_mismatch',lambda:legal(s,k,q))
 rr=plant('mixed');rr[1]['E8_denominator']+=1
 reject('wrong_E8_denominator',lambda:compare(M.summary(plant('mixed')),M.summary(rr)))
 rr=plant('key');rr[2]['row'],rr[2]['column']=rr[2]['column'],rr[2]['row'];reject('transposition_serialized_matrix',lambda:M.summary(rr))
 # Deliberately faulty denominators applied to the real predicate consumer.
 g={**I.FLOOR,'closure_status':'EXACT','triangle_failures':0,'max_offsets':0};h=[0]*64;h[0]=6;h[4]=8;h[8]=31;o=[36]*64
 bad=I.decision(g,h,[32]*64,0);reject('wrong_opportunity_denominator',lambda:compare({'C5':1},{'C5':bad['C5']}))
 z=M.summary(plant('source'));bad=copy.deepcopy(z);bad['strata']['en']['J5'][VIEWS[2]]['full']['total']=bad['strata']['en']['J5'][VIEWS[2]]['full']['mean'];reject('mean_difference_for_variance',lambda:compare(z,bad))
 # K=e, R=-e: Var(R-K)=4, whereas Var(R)-Var(K)=0.
 rs=plant('source')
 for r in rs:
  e=1 if r['row']<2 else -1;r.update(J5=e if r['arm']=='K0' else -e)
 z=M.summary(rs);bad=copy.deepcopy(z);bad['strata']['en']['J5'][VIEWS[2]]['full']['source']=0;reject('difference_of_component_magnitudes',lambda:compare(z,bad))
 z=M.summary(plant('decimal'));bad=copy.deepcopy(z);v=bad['strata']['en']['E8'][VIEWS[2]]['full'];v['total']=1.93e-34;v['fractions']={c:1 for c in COMPONENTS[1:]};reject('constant_float_fraction_fault',lambda:compare(z,bad))
 txt=M.table(z);lines=txt.splitlines(True);lines[2],lines[3]=lines[3],lines[2];reject('rendered_report_order',lambda:compare(txt,''.join(lines)))
 save(D/'CONTROLS.json',{'status':'PASS','literal_boundaries':literal,'serialized_full_allocation':allocation,'faults':caught,'fault_expectations':'Every listed mutation must reject through a real legal/parser/report/predicate consumer or fail exact independently specified truth comparison. Constants must be exact zero with undefined fractions; paired differences must precede projection.','seconds':time.monotonic()-t,'repairs':[]})
 clock('stage2_all_controls_checkpoint')
if __name__=='__main__':controls()
