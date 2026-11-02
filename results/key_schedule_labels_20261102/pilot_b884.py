from partb884 import *
clock('b_fullsize_pilot_before');rows=[]
for j in range(4):
 kind='GIBBS'if j<2 else'PLAIN';a=plant('bpilot'+str(j),884470000+j,j,kind);p=packet(a,4);z=solve(p,30);r=grade(p,z,a);rows.append(r);print('B_PILOT',r['id'],r['status'],r['nodes'],r['correct'],r['seconds'],flush=True)
write(D/'B_PILOT.json',dict(rows=rows,purpose='full-size operational pilot before the primary curve; not a new success gate'))
checkpoint('b_fullsize_pilot_complete',successes=sum(r['pass_case']for r in rows),n=len(rows))
