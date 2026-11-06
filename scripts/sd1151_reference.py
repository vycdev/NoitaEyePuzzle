"""Independent pinned physical re-encryption for every returned witness."""
from sd1151_models import *
def extra(path):
 dst=P/path
 if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(subprocess.check_output(['git','show',PIN+':'+path]))
 return dst
extra('scripts/m97_1149_verify.py')
REF=load('scripts/m97_1149_verify.py',{'reference'},M97)
CK=load('scripts/ck1144_models.py',{'cut','initial_state','phase','starts','encode','literal'},dict(M96=PD,M93={},HOSTS=['DENSITY_QUAD','READER_EXCHANGE_K0']))
def reference(name,key,pt):
 if name.startswith('CK_'):
  d=dict(host='DENSITY_QUAD',n=83,A=27,P=49,switch=49);return CK['literal'](d,name[3:],key,pt)
 if name[:2] in ('C_','E_','P_'):return DRIVE['literal'](descriptor(name),key,pt)
 if name in ('QROW','TRIROW'):
  k,u,v,q=key;out=[]
  for row in pt:
   cur=q;previous=0;ct=[]
   for a in row:
    h=(u*previous+v*previous*previous) if name=='QROW' else (u*(previous*(previous+1)//2)+v*(previous%3))
    step=k*(1+(a+h)%82);cur=(cur+step)%83;ct.append(cur);previous=a
   out.append(ct)
  return out
 return REF['reference'](name,key,pt)
def verify(z):
 assert encode(z['name'],z['key'],z['plaintext'])==z['ciphertext']
 assert reference(z['name'],z['key'],z['plaintext'])==z['ciphertext']
 inverse_check(z['name'],z['key'],z['plaintext'],z['ciphertext'])
 assert all(checks(measures(z['ciphertext'])).values())
 return sum(map(len,z['ciphertext']))
