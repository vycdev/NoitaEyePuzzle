from common916 import *
from source916 import packet

def solve867(p,key,path,cap=5,crib=None,binary='solver867'):
 n=p['N'];a=p['A'];r=key['read'];X=key['X'];Y=key['Y'];m=maps(key)
 lines=[f'{n} {a} {len(p["cipher"])} {cap} {p["solver_seed"]}',' '.join(map(str,r)),' '.join(map(str,key['D'])),' '.join(map(str,m))]+[str(len(b))+' '+' '.join(map(str,b)) for b in p['cipher']]
 ip=path.with_suffix('.txt');ip.write_text('\n'.join(lines)+'\n');t=time.monotonic();subprocess.run([str(G/binary),str(ip),str(path)],check=True,timeout=cap+30);charge('R0',time.monotonic()-t)
 return read(path)
if __name__=='__main__':
 clock('stage0_R0_before');rows=[];outs=[]
 for i in range(2):
  p,t=packet('r0_'+str(i),i,91601000+i);op=G/(p['id']+'.output.json');z=solve867(p,t['key'],op);outs.append(pin(op));rows.append(dict(id=p['id'],status=z['status'],exact_plaintext=z['plaintext']==t['source']['pt'],exact_key=z['T']==maps(t['key']),exact_reencryption=all(PH.encrypt(t['key'],b)==c for b,c in zip(z['plaintext'],p['cipher'])),seconds=z['seconds'],counts=t['source']['counts'],ciphertext_isomorphs=sum(t['ciphertext_isomorphs']),changed_copy_letters=t['source']['copied_characters']))
 write(D/'R0_SEAL.json',dict(outputs=outs,before_grade_receipt=True));write(D/'R0.json',dict(passed=all(r['exact_plaintext'] and r['exact_key'] and r['exact_reencryption'] for r in rows),rows=rows));clock('stage0_complete',rows=rows)
