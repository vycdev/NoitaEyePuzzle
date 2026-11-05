"""Independent reduced census and supplied-key checks, without Eye data."""
from ec1075_campaign import *
def qualify_nominal(m):
 clock('nominal_qualification_start',machine=m);rng=random.Random(1075000000+ACTIVE.index(m));rows=[];caught={1:False,2:False,3:False}
 for j in range(4):
  lo=rng.randrange(DOMAINS[m]-64);hi=lo+64;key=rng.randrange(lo,hi);text=[[rng.randrange(27)for _ in range(42)]for _ in range(3)];ct=physical(m,key,text);expected=oracle(m,ct,lo,hi,enforce=False);obj,call=solve(m,ct,f'{m}_reduced{j}',lo,hi,enforce=False);assert obj['witnesses']==expected
  faults=[]
  for f in [1,2,3]:
   mut,c=solve(m,ct,f'{m}_reduced{j}_fault{f}',lo,hi,fault=f,enforce=False);different=mut['witnesses']!=expected;caught[f]|=different;faults.append(dict(fault=f,caught=different,call=c))
  rows.append(dict(j=j,lo=lo,hi=hi,key=key,agrees=True,call=call,faults=faults))
 key=rng.randrange(DOMAINS[m]);text=[[rng.randrange(27)for _ in range(n)]for n in L];ct=physical(m,key,text);obj,call=solve(m,ct,f'{m}_supplied_key',key,key+1,enforce=False);assert obj['text']==text
 try:price_obj,price=solve(m,ct,f'{m}_synthetic_full_domain_price',enforce=False,cap=1800)
 except subprocess.TimeoutExpired as e:
  price=dict(seconds=float(e.timeout),status='UNKNOWN_PRICE_CAP',lower_bound_seconds=float(e.timeout),nominal_domain=DOMAINS[m],coverage_credit=0)
  write(R/f'{m}_PRICE_CAP1075.json',price)
 result=dict(machine=m,passed=all(caught.values()),reduced=rows,fault_classes_caught=caught,supplied_key_roundtrip=call,price=price,domain=DOMAINS[m],admissibility=False)
 write(R/f'{m}_CONTROLS_PRICE1075.json',result);clock('nominal_qualification_complete',machine=m,seconds=price['seconds']);checkpoint(f'{m} nominal-domain controls and synthetic price');return result

def main():
 clock('implementation_preplant_start')
 # Literal recipe copies must be identical except for owned bookkeeping import.
 for kind in ['na','m82']:
  old=(ROOT/f'scripts/ec1070_{kind}_recipes.py').read_text();new=(ROOT/f'scripts/ec1075_{kind}_recipes.py').read_text();assert new==old.replace('ec1070','ec1075')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ec1075_engine.cpp'),'-o',str(G/'ec1075_engine')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ec1075_draw.cpp'),'-o',str(G/'ec1075_draw')],check=True)
 # Existing complete1070qualification remains immutable and exactly applicable
 # to the byte-identical engine used for Stage1/2; independently repeat reduced
 # complete witness comparisons and supplied-key tests under owned1075calls.
 prior=read(ROOT/'results/exact_census_1070_20261105/CONTROLS1070.json')['machines'];checks=[]
 for mi,m in enumerate(STAGE1+STAGE2):
  rng=random.Random(1075020000+mi);ctrl=next(x for x in prior if x['machine']==m);cores=ctrl['lawful_core_keys'];rows=[]
  for j in range(4):
   lo=rng.choice(cores)if m in NA else rng.randrange(DOMAINS[m]-64);hi=lo+(83 if m in NA else 64);key=rng.randrange(lo,hi);text=[[rng.randrange(27)for _ in range(24)]for _ in range(3)];ct=physical(m,key,text);expected=oracle(m,ct,lo,hi,enforce=True);obj,c=solve(m,ct,f'qualification_{m}_{j}',lo,hi);assert expected==obj['witnesses'];rows.append(c)
  key=rng.choice(cores)+rng.randrange(83)if m in NA else rng.randrange(DOMAINS[m]);text=[[rng.randrange(27)for _ in range(n)]for n in L];ct=physical(m,key,text);obj,c=solve(m,ct,f'qualification_{m}_supplied',key,key+1);assert obj['text']==text
  checks.append(dict(machine=m,reduced=rows,supplied=c,historical_three_faults=ctrl['fault_classes_caught']));print('qualified',m,flush=True)
 # Pin training copies and independently regenerate the exact1070 v3 table.
 training=[]
 for bid in [11,84]:
  source=ROOT/f'results/exact_census_1070_20261105/generated/books/A27_{bid}.txt';dest=G/f'books/A27_{bid}.txt';dest.write_bytes(source.read_bytes());training.append(dict(book=bid,source=pin(source),copy=pin(dest)))
 from ec1075_readability import model
 model();assert sha(G/'readability27.npy')==read(ROOT/'results/exact_census_1070_20261105/CAMPAIGN_FREEZE1070.json')['language_table']['sha256']
 write(R/'IMPLEMENTATION_FREEZE1075.json',dict(before_any_plant=True,engine=pin(G/'ec1075_engine'),engine_identical_to1070=sha(ROOT/'scripts/ec1075_engine.cpp')==sha(ROOT/'scripts/ec1070_engine.cpp'),draw_engine=pin(G/'ec1075_draw'),files=[pin(p)for p in sorted((ROOT/'scripts').glob('ec1075*'))],training=training,language_table=pin(G/'readability27.npy'),a27_v3_source=pin(ROOT/'scripts/m82_1061_readability.py'),checks=checks,selectors_frozen=True,correction='1070legal decoding tests read-bank membership and universal no-double predicate only on1058machines; opening prefixes follow automatically from deterministic identical resets. No passage enters legality. Full-size input canonical openings checked in1075; actual no-doubles only needs explicit conditional source/keydrawing in Stage3; Stage1/2 retain1070generator/key law.'))
 clock('implementation_preplant_complete');checkpoint('freeze identical census engine, repeated controls, nominal sampler and v3 selectors before plants')
if __name__=='__main__':main()
