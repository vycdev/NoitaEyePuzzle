from s3c1230_verify import *
def main():
 rows=[]
 for d in hosts():
  for j in range(2):
   a=read(G/'answers'/('control_'+d['name']+'_'+str(j)+'.json'));pt=a['plaintext'];c,v=next((c,v)for c,v in edges()if v[1]>=49);bad=[r.copy()for r in pt];bad[v[0]][v[1]]=(bad[v[0]][v[1]]+1)%27;ct=physical(d,a['key'],a['sigma'],bad);proof=read(G/'outputs'/('fault_'+d['name']+'_'+str(j)+'.json'));assert proof['status']=='REJECTS'and len(proof['keys'])==16
   for r in proof['keys']:assert verify_key(d,r['key'],ct,r),(d['name'],j,r)
   rows.append(dict(name=d['name'],case=j,orientations=16))
  print('FAULT_VERIFIED',d['name'],flush=True)
 dump('FAULT_CERTIFICATES1230',dict(utc=utc(),status='PASS',rows=rows,independent_scalar=True))
if __name__=='__main__':main()
