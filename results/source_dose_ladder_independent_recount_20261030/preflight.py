import copy, json, pathlib, time
import recount as R
P=R.O
rows=[json.loads(x) for x in (R.G/'pilot_preflight'/'projection.jsonl').open()]
# Balanced real pilot of a selected source arm, its nulls and paired controls.
sub=[x for x in rows if (x['stage']=='dose0' and x['id'] in ('NAT','M0')) or (x['stage']=='pilot' and x['id'] in ('NAT','M0','PLANT_FULL'))]
a=R.tally(sub); assert len(a)==40 and len({x['trial'] for x in a if x['stage']=='pilot'})==8
for x in a:
 assert x['S2']==sum(x['lag_counts'][:32]); assert all(e<=r for e,r in zip(x['events'],x['risk']))
# Planned-size artificial serialized lag-count test: 16 EN and 16 FI per arm.
serial=[]
for j in range(32):
 for arm,e in [('NAT',.4),('PLANT',.3)]:
  early=round(e*100);v=[0]*64
  for i in range(early):v[i%8]+=1
  for i in range(100-early):v[8+i%24]+=1
  serial.append({'id':arm,'trial':470000000+j,'language':'en' if j<16 else 'fi','counts':v})
roundtrip=json.loads(json.dumps(serial)); assert all(sum(x['counts'][:32])==100 for x in roundtrip)
assert all(sum(roundtrip[2*j+1]['counts'][:8])/100-sum(roundtrip[2*j]['counts'][:8])/100 < -.099999999999 for j in range(32))
# Exhaustive nearest rank and ties, missing hazard, boundary decisions.
assert R.interval([])==[None,None] and R.interval([3,1,2])==[1,3]
curves={k:[{'dose':0.,'S2':55},{'dose':1.,'S2':79}] for k in R.ARMS}
assert all(R.select(curves,80)[0][k]==0 for k in R.ARMS)
assert R.decision({'control':False},{'a':.1})=='FAILED_CONTROL'
assert R.decision({'control':True},{'a':.071})=='PILOT_STOP'
assert R.decision({'control':True},{'a':.07})=='PILOT_PASS'
# Pre-freeze sample serial round trip and full calculation on the real subset.
copy_sub=json.loads(json.dumps(sub));assert R.tally(copy_sub)==a
for key in ['NAT','M0','PLANT_FULL']:
 v=[x for x in a if x['stage']=='pilot' and x['id']==key];assert len(v)==8;R.cell(v);R.boot(v,'E8',32)
q=copy.deepcopy(sub[0]);old=R.counts(q['S']);changed=False
for body in q['S']:
 for i in range(1,len(body)):
  oldval=body[i];body[i]=(oldval+1)%83
  if R.counts(q['S'])!=old:changed=True;break
  body[i]=oldval
 if changed:break
assert changed
R.write(P/'PREFLIGHT_DETAIL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'balanced_real_records':len(a),'planned_size_serialized_point10':32,'subset_empty_serial_rebuild':'PASS','selection_boundaries':'PASS','pilot_branches':'PASS','changed_symbol_recomputed':'PASS','limitations':['Full same-schema comparison/report/empty rebuild and all semantic mutation classes were not rehearsed before freeze.','Pilot subset does not cover all six observed development rounds or a selected zero-dose arm.']})
