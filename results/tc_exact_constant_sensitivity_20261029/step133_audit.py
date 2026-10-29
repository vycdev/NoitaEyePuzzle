import os,sys,json,hashlib,time,datetime,collections,decimal, fractions,pathlib,importlib.util
os.environ.update({k:'1' for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']});sys.dont_write_bytecode=True
P=pathlib.Path(__file__).parent; F=fractions.Fraction; D=decimal.Decimal
start=time.monotonic(); clock=[]
def stamp(stage):
 clock.append({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':round(time.monotonic()-start,3)}); (P/'CLOCK.json').write_text(json.dumps(clock,indent=2)+'\n'); assert time.monotonic()-start<7150
def save(name,x): (P/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def loadlines(p):
 with open(p) as f:return [json.loads(x) for x in f]
stamp('precheck start')
proto=json.loads((P/'PROTOCOL.json').read_text()); assert hashlib.sha256((P/'PROTOCOL.json').read_bytes()).hexdigest()==(P/'PROTOCOL.sha256').read_text().strip()
for x in proto['manifest_files']:
 p=pathlib.Path(x['path']);p=p if p.is_absolute() else pathlib.Path(f"/Users/vycdev/code/NoitaEyePuzzle-lane{x['lane']}")/p
 assert p.stat().st_size==x['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],str(p)
# Hand-built rational boundary cases: each cutoff below/at/above, inclusive.
b0,b1,c0,c1=map(F,['110.904','110.9041095890411','32.5091324','32.50913242009129']); e0,e1=F('0.227'),F(15,66)
fixtures=[]
for name,cut,op in [('b primary',b0,'ge'),('b published',b1,'ge'),('C6 primary',c0,'ge'),('C6 published',c1,'ge'),('E8 primary',e0,'le'),('E8 fraction',e1,'le'),('S2',F(66),'le')]:
 vals=[cut-F(1,10**12),cut,cut+F(1,10**12)]; actual=[v>=cut if op=='ge' else v<=cut for v in vals]; expected=[False,True,True] if op=='ge' else [True,True,False];assert actual==expected;fixtures.append({'cutoff':name,'observed':actual})
assert b0<b1 and c0<c1 and e0<e1
assert [b0 >= b0, b0 >= b1] == [True,False]
assert [c0 >= c0, c0 >= c1] == [True,False]
assert [e1 <= e0, e1 <= e1] == [False,True]
spec=importlib.util.spec_from_file_location('independent','/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/independent.py');ind=importlib.util.module_from_spec(spec);spec.loader.exec_module(ind)
opening=[24,24,24,5,9,5,20,20,20]
def recount(q):
 S=q['S']; assert [len(a) for a in S]==[98,102,117,101,136,123,118,119,113]
 counts=[collections.Counter(a[o:]) for a,o in zip(S,opening)]; ns=[len(a)-o for a,o in zip(S,opening)]; n=sum(ns); assert n==876
 total=sum(counts,collections.Counter()); b=F(83*sum(v*v for v in total.values()),n)-n
 # direct integer expansion of centered between-body covariance
 cross=sum(sum(counts[i][v]*counts[j][v] for v in range(83)) for i in range(9) for j in range(i+1,9)); sizes=sum(ns[i]*ns[j] for i in range(9) for j in range(i+1,9)); c=F(166*cross-2*sizes,n)
 lag=[0]*32
 for i in range(9):
  for j in range(i+1,9):
   a,z=S[i],S[j]; end=min(len(a),len(z));d=next((t for t in range(end) if a[t]!=z[t]),end)
   if 0<d<end:
    for k in range(1,33):
     if d+k<end and a[d+k]==z[d+k]:lag[k-1]+=1
 return b,c,sum(lag),sum(lag[:8])
def key(q,l):return (q['id'],q['trial']) if l==2 else (q['level'],q['trial'])
stages=[(2,'pilot',4),(2,'screen',3),(2,'confirm',3),(13,'pilot',3),(13,'confirm',3)];data={}; tests=[]
for lane,stage,num in stages:
 root=pathlib.Path(f'/Users/vycdev/code/NoitaEyePuzzle-lane{lane}/results/'+('two_class_deck' if lane==2 else 'two_class_redteam')+'_20261029/generated')
 packets=loadlines(root/f'{stage}_packets.jsonl');scores=loadlines(root/f'{stage}_scores.jsonl'); ps={key(x,lane):x for x in packets}; ss={key(x,lane):x for x in scores};assert len(ps)==len(packets) and len(ss)==len(scores) and ps.keys()==ss.keys()
 tc=[q for q in packets if (q['id'].startswith('TC-') if lane==2 else q['level']==3)]
 for q in tc[:num]:
  s=ss[key(q,lane)];b,c,s2,e=recount(q); measured=ind.measure(q,opening)
  for k,v in [('b',b),('C6',c),('S2',s2),('E8',F(e,s2) if s2 else None)]:
   assert (v is None and s[k] is None and measured[k] is None) or (v is not None and abs(float(v)-s[k])<=1e-9 and abs(float(v)-measured[k])<=1e-9),(lane,stage,q['trial'],k,v,s[k],measured[k])
  assert s2==q['values']['S2'];assert e==sum(d<=8 for row in q['values']['rows'] for d in row['distances'])
  for scalar in ['flatness','b','bc','T_b','T_bc','EW_b']:
   assert abs(measured[scalar]-s[scalar])<=1e-9,(lane,stage,q['trial'],scalar)
  bc=[set(range(o)) for o in opening]
  for h in q['H']:
   bc[h['i']].update(range(h['start'],h['end']));bc[h['j']].update(range(h['other_start'],h['other_end']))
  assert all(all(0<=v<len(q['S'][i]) for v in a) for i,a in enumerate(bc))
  tests.append({'run':lane,'stage':stage,'id':q.get('id','TC-m16-L3'),'trial':q['trial'],'unmasked_opening_cardinality':876,'unmasked_combined_cardinality':1027-sum(map(len,bc)),'S2':s2,'E8_numerator':e,'E8_denominator':s2,'max_scalar_error':max(abs(float(v)-s[k]) for k,v in [('b',b),('C6',c),('S2',s2),('E8',F(e,s2))] if s2)})
 data[(lane,stage)]=(tc,ss)
assert len(tests)==16
save('PRECHECK.json',{'status':'PASS','boundary_fixtures':fixtures,'packet_checks':tests,'joins':'unique and complete across TC and controls','mask':'876 positions per packet','elapsed_seconds':time.monotonic()-start,'forecast':'under 30 minutes based on 16 independent recounts; no statistical power claim'})
stamp('precheck PASS before aggregation')
# All-row recounts only return S2/E8, and direct exact b/C6 as needed; exact values are packet arithmetic.
coh=collections.defaultdict(list)
for (lane,stage),(tc,ss) in data.items():
 for q in tc:
  score=ss[key(q,lane)]; b,c=F(str(score['b'])),F(str(score['C6']))
  # Saved lag distances supply exact onset counts; use direct packet recount only for cutoff ambiguity.
  distances=[d for row in q['values']['rows'] for d in row['distances']];s2=len(distances);e=sum(d<=8 for d in distances)
  assert s2==score['S2']==q['values']['S2']; assert (s2==0 and score['E8'] is None) or (s2 and abs(e/s2-score['E8'])<=1e-9)
  if min(abs(float(b-x)) for x in (b0,b1))<=1e-9 or min(abs(float(c-x)) for x in (c0,c1))<=1e-9:
   rb,rc,rs,re=recount(q);assert rs==s2 and re==e and abs(float(rb-b))<=1e-9 and abs(float(rc-c))<=1e-9;b,c=rb,rc
  name=f"{109 if lane==2 else 113} {stage} "+(q['id'] if lane==2 else 'TC-m16-L3');coh[name].append((q['trial'],b,c,s2,e))
assert {k:len(v) for k,v in coh.items()}==proto['inventory']
tables={};flips=[]
for name,rows in coh.items():
 counts=collections.Counter(); check=collections.Counter()
 for trial,b,c,s2,e in rows:
  def classify(bt,ct):
   co=b>=bt and s2<=66;return co,co and c>=ct
  old=classify(b0,c0); cases={'b_only':classify(b1,c0),'C6_only':classify(b0,c1),'both':classify(b1,c1)}
  low=(s2>0 and F(e,s2)<=e0); newlow=(s2>0 and F(e,s2)<=e1)
  counts['corner']+=old[0];counts['triple']+=old[1];counts['E8']+=low
  for k,(co,tr) in cases.items():
   counts[k+'_corner']+=co;counts[k+'_triple']+=tr
   for metric,a,z in [('corner',old[0],co),('triple',old[1],tr)]:
    if a!=z:flips.append({'cohort':name,'trial':trial,'comparison':k,'metric':metric,'b_minus_primary':str(b-b0),'b_minus_published':str(b-b1),'C6_minus_primary':str(c-c0),'C6_minus_published':str(c-c1)})
  counts['E8_new']+=newlow
  if low!=newlow:flips.append({'cohort':name,'trial':trial,'comparison':'E8_only','metric':'low_E8','distance_primary':str(F(e,s2)-e0),'distance_fraction':str(F(e,s2)-e1)})
  # Independent implementation: cross multiplication only, no Fraction ordering.
  ge=lambda x,y: x.numerator*y.denominator>=y.numerator*x.denominator
  le=lambda x,y: x.numerator*y.denominator<=y.numerator*x.denominator
  for k,bt,ct in [('primary',b0,c0),('b_only',b1,c0),('C6_only',b0,c1),('both',b1,c1)]:
   cc=ge(b,bt) and s2<=66;tt=cc and ge(c,ct);check[k+'_corner']+=cc;check[k+'_triple']+=tt
  check['E8']+=s2>0 and le(F(e,s2),e0);check['E8_new']+=s2>0 and le(F(e,s2),e1)
 assert check['primary_corner']==counts['corner'] and check['primary_triple']==counts['triple']
 for k in ['b_only','C6_only','both']:
  for m in ['corner','triple']:assert check[k+'_'+m]==counts[k+'_'+m]
 assert check['E8']==counts['E8'] and check['E8_new']==counts['E8_new']
 tables[name]={'n':len(rows),'primary':{'corner':counts['corner'],'triple':counts['triple'],'E8_low':counts['E8']},'comparisons':{k:{m:{'new':counts[k+'_'+m],'delta':counts[k+'_'+m]-counts[m]} for m in ['corner','triple']} for k in ['b_only','C6_only','both']},'E8_only':{'new':counts['E8_new'],'delta':counts['E8_new']-counts['E8']}}
# Verify every baseline actually printed in original receipts.
for stage in ['pilot','screen','confirm']:
 receipt=json.loads(pathlib.Path(f'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/{stage.upper()}.json').read_text())
 for cell,entry in receipt['cells'].items():
  name=f'109 {stage} {cell}'
  if name in tables:
   v=tables[name]['primary'];assert (v['corner'],v['triple'])==(entry['corner'],entry['triple'])
# Explicit published baseline confirmations.
for name,corner,triple,low in [('109 confirm TC-m16-L2',10,7,1),('109 confirm TC-m16-L3',15,10,0),('113 confirm TC-m16-L3',16,13,None)]:
 v=tables[name]['primary'];assert (v['corner'],v['triple'])==(corner,triple);assert low is None or v['E8_low']==low
save('COUNTS.json',tables);save('FLIPS.json',flips);save('VERIFICATION.json',{'status':'PASS','method':'independent cross-multiplication of saved scalar decimal values; E8 integer distances; ambiguous b/C6 directly recounted from packet' ,'confirm_baselines':'109 10/7 and 15/10; 113 16/13 match published receipts','flip_records':len(flips),'reading':'CHANGED' if flips else 'UNCHANGED'})
stamp('aggregation and independent verification PASS')
