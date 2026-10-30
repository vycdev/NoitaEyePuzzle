import json
import measure690 as m,pilot690 as p
for study in ('644','661'):
 p.clock('saved_field_audit_'+study+'_before');a=p.ROOT/'results'/p.FOLDERS[study]/'generated/main/rows.jsonl';b=m.G/('rows_'+study+'.jsonl');n=0
 with a.open() as x,b.open() as y:
  for left,right in zip(x,y,strict=True):
   r=json.loads(left);z=json.loads(right);assert (r['trial'],r['id'])==(z['trial'],z['arm'])
   q=r['lag_counts'];o=r['opportunities'];f=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['closure_status']!='UNKNOWN' and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
   C=int(f and r['doubles']==0 and 45<=sum(q[:32])<=95 and sum(q[:4])*144<=6*sum(o[:4]) and sum(q[4:8])*144>=8*sum(o[4:8])); E=int(C and r['R']>=363 and r['J']>=111 and r['M']>=252)
   assert (C,E)==(z['C'],z['E']);assert (r['R'],r['J'],r['M'])==(z['R'],z['J'],z['M']);n+=1
 (m.D/('SAVED_AUDIT_'+study+'.json')).write_text(json.dumps({'status':'PASS','rows':n,'independent_saved_field_corner_and_event':True},indent=2)+'\n');p.clock('saved_field_audit_'+study+'_checkpoint')
