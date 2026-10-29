import controller as c, structure_audit as v
c.clock('continuation independent structure validation start')
q=c.rows(c.G/'pilot_packets.jsonl');s=c.rows(c.G/'pilot_scores.jsonl');out=[]
for x,y in zip(q[:16],s[:16]):
 z=v.structure(x)
 for k in ['passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures']:assert z[k]==y[k],(x['trial'],k,z[k],y[k])
 if y['closure_status']=='UNKNOWN':assert z['closures']<69
 else:assert z['closures']==y['closures']
 assert z['hits']==y['hits'];out.append({'trial':x['trial'],'arm':x['id'],'independent_structure_equal':True})
c.save('STRUCTURE_VALIDATION.json',{'packets':16,'pairs':8,'checks':out,'status':'PASS'})
c.clock('continuation independent structure validation checkpoint')
