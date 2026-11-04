from osf999_common import *
from osf999_laws import *
from osf999_copy_exact import exact_copy
def main():
 assert(R/'PUSHED_LAWS999.json').exists();f=read(R/'LAWS999.json');assert sha(ROOT/'scripts/osf999_laws.py')==f['code_sha256']
 assert not(R/'EYE_LAW_STARTED999.json').exists(),'ONE_LAW_APPLICATION_ONLY'
 write(R/'EYE_LAW_STARTED999.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_sha256=sha(R/'LAWS999.json')))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==f['raw_pin']
 ct=[json.loads(raw)['messages'][n]['values'][1:]for n in NAMES];validate_framing(ct);write(G/'EYE_INPUT.json',dict(ciphertext=ct));assert sha(G/'EYE_INPUT.json')==PACKET_SHA
 from osf999_nullcert import independent_blocks
 hits=independent_blocks(ct);pairs=[[h['i'],h['s'],h['j'],h['u'],h['n']]for h in hits if h['d']!=0]
 rows=[dict(map=m['id'],r=m['r'],k=m['k'],A=A,capacity=capacity(ct,m,A),copy=exact_copy(ct,m,pairs,A),fallback_capacity=capacity(ct,m,A,2))for m in menu()for A in[27,30]]
 free={}
 for A in[27,30]:
  free[str(A)]=free_r(ct,A,120,seed=999030999)
  write(R/'EYE_LAWS_PROGRESS999.json',dict(rows=rows,free=free))
 out=dict(raw_reads=1,packet_sha256=PACKET_SHA,rows=rows,free=free,nonzero_copy_pairs=len(pairs),capacity_holds={str(A):sum(z['capacity']['label']=='CAPACITY_HOLDS'for z in rows if z['A']==A)for A in[27,30]},fallback_holds={str(A):sum(z['fallback_capacity']['label']=='CAPACITY_HOLDS'for z in rows if z['A']==A)for A in[27,30]},before_any_language_fit=True)
 write(R/'EYE_LAWS999.json',out);fr=read(R/'FREE_R999.json');fr['eye']=free;write(R/'FREE_R999.json',fr)
 print(canon(dict(capacity_holds=out['capacity_holds'],fallback_holds=out['fallback_holds'],free={a:{k:v for k,v in z.items()if k in['label','minimum','lower_bound','upper_bound']}for a,z in free.items()})))
if __name__=='__main__':stage('stage1_eye_laws',main)
