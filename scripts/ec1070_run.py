"""Synthetic controls and exact calls for the frozen finite puzzle recipes."""
from ec1070_common import *
import functools
_NS=None

def namespaces():
 global _NS
 if _NS is None:
  _NS=list(recipe_modules())
  for ns in _NS:
   for k in ['gf_mul','gf_power']:
    if k in ns:ns[k]=functools.lru_cache(None)(ns[k])
  na=_NS[0];original_update=na['update']
  @functools.lru_cache(8192)
  def cached_update(m,k,u,v,a,b):return original_update(m,(k,u,v,0),a,b)
  def update(m,key,a,b):return cached_update(m,*key[:3],a,b)
  na['update']=update
  original_law=na['no_double_key']
  @functools.lru_cache(None)
  def legal(m,k,u,v):return original_law(m,(k,u,v,0))
  na['no_double_key']=lambda m,key:legal(m,*key[:3])
 return _NS

def tuple_key(index):
 q=index%83;index//=83;v=index%82;index//=82;u=index%82;k=index//82+1
 return k,u,v,q

def parts(m,key):
 na,other=namespaces()
 if m in NA:
  kk=tuple_key(key);return na['initial'](m,kk),None,na['READERS'],kk
 reset,actions,bank=other['other_recipe'](m,key)
 return reset,actions,bank,None

def physical(m,key,text,fault=0):
 na,other=namespaces();reset,actions,bank,kk=parts(m,key);out=[];d=list(reset)
 for bi,row in enumerate(text):
  if fault!=2 or bi==0:d=list(reset)
  b=0;ct=[]
  for a in row:
   action=na['update'](m,kk,a,b) if m in NA else actions[a]
   if fault==1:d=[d[x]for x in action]
   ct.append(d[bank[a]])
   if fault!=1:d=[d[x]for x in action]
   b=a
  out.append(ct)
 return out

def oracle(m,cipher,lo,hi,enforce=True):
 na,_=namespaces();out=[]
 for key in range(lo,hi):
  reset,actions,bank,kk=parts(m,key)
  if m in NA and enforce and not na['no_double_key'](m,kk):continue
  pt=[];ok=True
  for row in cipher:
   d=list(reset);b=0;pr=[]
   for y in row:
    try:a=[d[x]for x in bank].index(y)
    except ValueError:ok=False;break
    pr.append(a);action=na['update'](m,kk,a,b)if m in NA else actions[a];d=[d[x]for x in action];b=a
   if not ok:break
   pt.append(pr)
  if ok:out.append(dict(key=key,text=pt))
 return out

def solve(m,cipher,label,lo=0,hi=None,fault=0,enforce=True,laws=False,cap=120):
 hi=DOMAINS[m]if hi is None else hi
 inp=G/'inputs'/f'{label}.txt';inp.parent.mkdir(parents=True,exist_ok=True)
 inp.write_text(str(len(cipher))+'\n'+'\n'.join(str(len(b))+' '+' '.join(map(str,b))for b in cipher)+'\n')
 args=[str(G/'ec1070_engine'),m,str(lo),str(hi),str(fault),str(int(enforce))]+(['laws']if laws else [])
 tick=time.monotonic();res=subprocess.run(args,input=inp.read_text(),text=True,capture_output=True,timeout=cap,check=True);seconds=time.monotonic()-tick
 obj=json.loads(res.stdout);output=G/'outputs'/f'{label}.json';write(output,obj)
 receipt=dict(machine=m,label=label,lo=lo,hi=hi,fault=fault,enforce_admissibility=enforce,laws_only=laws,seconds=seconds,input=pin(inp),output=pin(output),nominal_keys_covered=obj['nominal_keys_covered'],admissible_keys=obj['admissible_keys'],legal_keys=obj['legal_keys'])
 with (G/'CALLS1070.jsonl').open('a')as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
 return obj,receipt

def stage1():
 clock('stage1_start');assert (R/'FREEZE1070.json').exists()
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ec1070_engine.cpp'),'-o',str(G/'ec1070_engine')],check=True)
 rows=[]
 for mi,m in enumerate(MACHINES):
  clock('stage1_machine',machine=m);rng=random.Random(1070000000+mi);cs=[];caught={1:False,2:False,3:False}
  lawobj=None;lawcall=None
  if m in NA:
   lawobj,lawcall=solve(m,[],f'qualified_laws_{m}',laws=True)
  lawful_bases=lawobj['admissible_core_keys'] if lawobj else None
  for j in range(4):
   lo=rng.choice(lawful_bases) if lawful_bases else rng.randrange(DOMAINS[m]-64);hi=lo+(83 if lawful_bases else 64);key=rng.randrange(lo,hi)
   text=[[rng.randrange(27)for _ in range(42)]for _ in range(3)];cipher=physical(m,key,text)
   # The raw mechanical diagnostic is necessary when the universal no-double
   # subset is empty. It never earns a lawful plant or recovery-gate credit.
   expected=oracle(m,cipher,lo,hi,enforce=False);obj,call=solve(m,cipher,f'qualified_control_{m}_{j}',lo,hi,enforce=False)
   equal=obj['witnesses']==expected;assert equal,(m,j,'oracle mismatch')
   faults=[]
   for fault in [1,2,3]:
    mutant,rc=solve(m,cipher,f'qualified_control_{m}_{j}_fault{fault}',lo,hi,fault,enforce=False);different=mutant['witnesses']!=expected;caught[fault]|=different;faults.append(dict(fault=fault,caught=different,call=rc))
   lawful_expected=oracle(m,cipher,lo,hi,enforce=True)if m in NA else expected
   lawful,lc=solve(m,cipher,f'qualified_control_{m}_{j}_lawful',lo,hi)
   assert lawful['witnesses']==lawful_expected
   cs.append(dict(seed=1070000000+mi,key=key,range=[lo,hi],complete_key_text_agrees=equal,witnesses=len(expected),call=call,lawful_call=lc,faults=faults))
  text=[[rng.randrange(27)for _ in range(n)]for n in L];key=(rng.choice(lawful_bases)+rng.randrange(83)) if lawful_bases else rng.randrange(DOMAINS[m]);cipher=physical(m,key,text)
  obj,call=solve(m,cipher,f'qualified_fullsize_{m}',key,key+1,enforce=False)
  roundtrip=obj['text']==text and physical(m,key,obj['text'])==cipher
  lawful_key=True
  if m in NA:lawful_key=namespaces()[0]['no_double_key'](m,tuple_key(key))
  # Price the full nominal domain on independent random source; NA additionally
  # certifies the exact q-independent lawful-key count across all core tuples.
  rcipher=physical(m,rng.randrange(DOMAINS[m]),[[rng.randrange(27)for _ in range(n)]for n in L])
  po,price=solve(m,rcipher,f'qualified_price_{m}')
  if lawobj:assert po['admissible_keys']==lawobj['admissible_keys']
  valid=roundtrip and all(caught.values()) and (m not in NA or lawful_key)
  row=dict(machine=m,nominal_domain=DOMAINS[m],controls=cs,fault_classes_caught=caught,raw_fullsize_roundtrip=roundtrip,fullsize_key_lawful=lawful_key,fullsize_call=call,lawful_count_call=lawcall,lawful_core_keys=lawful_bases,price=price,lawful_domain=po['admissible_keys'],status='CONTROL_PASS'if valid else'CONTROL_FAIL',reason=None if valid else'No lawful full-size control: universal no-double domain empty.'if po['admissible_keys']==0 else'Full-size supplied random key is outside frozen admissibility or semantic fault undetected.')
  rows.append(row);write(R/'CONTROLS1070.json',dict(machines=rows,engine=pin(G/'ec1070_engine'),source=pin(ROOT/'scripts/ec1070_engine.cpp'),independent=pin(ROOT/'scripts/ec1070_run.py')));print(m,row['status'],'price',round(price['seconds'],3),'lawful_domain',po['admissible_keys'],flush=True)
 write(R/'PRICE1070.json',dict(order=[r['machine']for r in sorted(rows,key=lambda r:r['price']['seconds'])],machines=[dict(machine=r['machine'],nominal_domain=r['nominal_domain'],seconds=r['price']['seconds'],status=r['status'],lawful_domain=r['lawful_domain'])for r in rows],workers=1,production_cap_seconds=120))
 write(R/'DEVELOPMENT_NOTE1070.json',dict(before_plants=True,initial=pin(R/'DEVELOPMENT_CONTROLS1070.json'),initial_engine=pin(G/'development_engine'),initial_outcome='Reduced machinery comparisons and all faults passed. Random nominal1058 diagnostic keys were outside lawful subset; provisional CONTROL_FAIL labels were setup qualification flags, not failed lawful solver controls. Final lawful controls use enumerated admissible cores. Three empty models remain CONTROL_FAIL. InitialWALL9price capped120s; optimize identity factoradic prefixes and rerun all controls/prices before any freeze/plant.',no_pilot_or_gate_outputs_seen=True))
 write(R/'ENGINE_FREEZE1070.json',dict(before_plants=True,engine=pin(G/'ec1070_engine'),sources=[pin(ROOT/'scripts/ec1070_engine.cpp'),pin(ROOT/'scripts/ec1070_run.py')],controls=pin(R/'CONTROLS1070.json'),price=pin(R/'PRICE1070.json'),gate_success_rule='4/4 exact + all9re-encrypt +0/4 null emissions; fixed in FREEZE1070 before any plants.'))
 clock('stage1_complete');checkpoint('checkpoint complete per-machine controls, admissibility census and measured full-domain prices')
if __name__=='__main__':stage1()
