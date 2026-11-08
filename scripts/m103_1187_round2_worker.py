"""Measured second-round admission; first-death enumeration is exact."""
from m103_1187_round2 import *
import m103_1187_admission as adm
from m103_1187_measure import measures,contract
from m103_1187_column import statistic,band
from m103_1187_source import source_packet
from m103_1187_independent import encrypt as independent_encrypt

def setup(name):
 # Reuse only the generic positive builder's root-coloring and repair logic.
 # It emits under this new literal rule, never under the original proposal.
 adm.encode=lambda name,key,pt,commuting=False: encode_r(name,key,pt,commuting)
 adm.physical=adm.encode;adm.key_draw=lambda name,seed:dict(affine=[1+seed%82,(seed//82)%83])

def encode_r(name,key,pt,commuting=False):
 u,v=key['affine'];T,N=rtable(name);rows=[]
 for b,row in enumerate(pt):
  s=0;r=[]
  for t,a in enumerate(row):
   if reset(b,t):s=0
   z=T[s][a];s=N[s][a]
   if t>=49:z=(z+7*b)%83 if commuting else chart(b)[z]
   r.append((u*z+v)%83)
  rows.append(r)
 return rows

def admission(name,out):
 setup(name);j=list(ROUND).index(name);ap=G/f'answers/round2a1_{name}.json';a1,obj=adm.construct(name,1187680000+j,12,ap);pairs=[]
 if obj:
  assert emit(name,obj['key']['affine'],obj['plaintext'])==obj['ciphertext']
  for i in range(8):
   p=G/f'answers/round2a2_{name}_{i}.json';res,x=adm.construct(name,1187681000+100*j+i,10,p)
   if not x:pairs.append(dict(status='CAP'));continue
   neg,_=measures(encode_r(name,x['key'],x['plaintext'],True));pos=x['metrics'];pairs.append(dict(status='COMPLETE',positive=pos['S_core'],null=neg['S_core'],passing=pos['S_core']>0 and pos['S_core']>neg['S_core'],plant=pin(p)))
 arms={}
 for lang,base in [('EN',1187620000),('FI',1187630000)]:
  vals=[]
  for i in range(100):
   pt,_=source_packet(lang,base+i)
   # The physical A30 extension changes only the letter range.
   A=max(27,max(sum(pt,[]))+1);base_name=BASE[name];T=[[emission(base_name,s,a) for a in range(A)] for s in range(FINITE[base_name])];N=[[step(name,s,a) for a in range(A)] for s in range(FINITE[base_name])];rows=[]
   for b,row in enumerate(pt):
    s=0;rr=[]
    for t,a in enumerate(row):
     if reset(b,t):s=0
     z=T[s][a];s=N[s][a];rr.append(z if t<49 else chart(b)[z])
    rows.append(rr)
   vals.append(statistic(rows))
  arms[lang]=band(vals)
 col=arms['EN']['q025']<=50<=arms['EN']['q975'];np=sum(x.get('passing',False) for x in pairs)
 write(out,dict(name=name,A1=a1,A2=dict(pairs=pairs,passing=np,verdict='PASS' if np>=6 else 'CAP' if any(x['status']=='CAP' for x in pairs) else 'FAIL'),A2c=dict(bands=arms,verdict='PASS' if col else 'FAIL'),fitted_class='6806affinenamings',scope='Secondroundnarrowmechanicalrule,notS83modelregrade'))

def flexibility(name,seed,conditioned,out):
 ct=random_packet(seed,conditioned);r=decode(name,ct);r.update(name=name,seed=seed,conditioned=conditioned)
 for w in r.get('witnesses',[]):assert independent_encrypt(name,w['key'],w['plaintext'])==ct
 r['all_returned_keys_independent_replay']=True
 # Every complete inverse path uses the same 6806 naming inventory. The
 # maximum first failure over it equals the first global UNSAT prefix.
 if r['status']=='UNSAT':
  h=r['first_death_cell'];prev=prefix(ct,h-1);yes=decode(name,prev);no=decode(name,prefix(ct,h));assert yes['status']=='SAT' and no['status']=='UNSAT';r['boundary_witness']=yes['witnesses'][-1];assert independent_encrypt(name,r['boundary_witness']['key'],r['boundary_witness']['plaintext'])==prev;r['bisection_boundary_checked']=True
 write(out,r)

def controls(out):
 rng=random.Random(1187698000);full=[]
 for name in ROUND:
  pt=[[rng.randrange(27) for _ in range(n)] for n in L];key=[rng.randrange(1,83),rng.randrange(83)];ct=emit(name,key,pt);assert independent_encrypt(name,key,pt)==ct;r=decode(name,ct,supplied=key);assert r['status']=='SAT' and r['witnesses'][-1]['plaintext']==pt;full.append(dict(name=name,correct=1027))
 write(out,dict(status='PASS',full=full,legality='Full6806tupleenumerationwithdeterministicinverseandliteralemitreplay. Thresholdfirstdeathreplayedexactlyatd-1SATanddUNSAT.',faults='Generic48miniatureexactlegality,twoindependentcontradictionsandnoinjectivitymutantalreadyinCONTROLS1187; affineadapterfullkeycontrolabove.'))
if __name__=='__main__':
 if sys.argv[1]=='admission':admission(sys.argv[2],Path(sys.argv[3]))
 elif sys.argv[1]=='controls':controls(Path(sys.argv[2]))
 else:flexibility(sys.argv[2],int(sys.argv[3]),bool(int(sys.argv[4])),Path(sys.argv[5]))
