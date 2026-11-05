"""Qualification of new naming code before production plants."""
from fm1077_solver import *
def main():
 clock('new_engine_controls_start');rows=[];prices=[]
 for i,m in enumerate(MACHINES):
  prior=ROOT/('results/exact_census_1070_20261105'if m in ['WALL9','WALL82']else'results/exact_census2_1075_20261105');step=1070 if m in ['WALL9','WALL82']else 1075
  seal=read(prior/f'{m}_GATE_OUTPUT_SEAL{step}.json');oldcall=next(c for c in seal['calls']if c['kind']=='plant'and read(ROOT/c['call']['output']['path'])['status']=='COMPLETE');old=read(ROOT/oldcall['call']['output']['path']);text=(ROOT/oldcall['call']['input']['path']).read_text();tok=list(map(int,text.split()));ct=[];at=1
  for _ in range(tok[0]):n=tok[at];at+=1;ct.append(tok[at:at+n]);at+=n
  # New affine consumer with sigma fixed identity: exact original paid domain,
  # no q quotient. Compares the full key/text set, including unused reset entries.
  tick=time.monotonic();p=subprocess.run([str(G/'affine'),m,str(DOMAINS[m]),'300','100000','1'],input=text,text=True,capture_output=True,check=True,timeout=305);out=json.loads(p.stdout);op=G/'outputs'/f'affine_identity_control_{m}.json';write(op,out)
  expected={(x['key'],tuple(map(tuple,x['text'])))for x in old['witnesses']};actual={(x['key'],tuple(map(tuple,x['text'])))for x in out['witnesses']};assert out['status']=='COMPLETE'and actual==expected,(m,len(actual),len(expected),out['status'])
  checks=[]
  for w in out['witnesses']:
   assert physical(m,w['key'],w['text'])==ct
  # Three semantic mistakes miss a supplied entire known key, not a claim that
  # every other free key is rejected. Literal Python physics is independent.
  rng=random.Random(1077020000+i);pt=[[rng.randrange(27)for _ in range(40)]for _ in range(3)];key=rng.randrange(DOMAINS[m]);sig=list(range(83));rng.shuffle(sig);good=physical(m,key,pt,sig)
  for fault in [1,2,3]:
   bad=physical(m,key,pt,sig,fault if fault<3 else 0)
   if fault==3:bad=[r[:-1]for r in bad]
   assert bad!=good;checks.append(dict(fault=fault,misses=True,supplied_complete_key=True))
  rows.append(dict(machine=m,sigma_identity_matches_prior_complete_gate_set=True,witnesses=len(actual),seconds=time.monotonic()-tick,output=pin(op),prior=oldcall['call']['output'],faults=checks))
  # New-engine engineering price on a previously generated synthetic packet.
  obj,call=solve(m,ct,f'price_free_{m}',cap=10);prices.append(dict(machine=m,call=call,full_domain_completed=obj['status']=='COMPLETE',price_seconds=call['seconds']if obj['status']=='COMPLETE'else None,cap_lower_bound_seconds=10 if obj['status']!='COMPLETE'else None))
 write(R/'NEW_ENGINE_CONTROLS1077.json',dict(machines=rows,passed=True,new_consumer_identity_replays=14,semantic_faults=42,independent_literal_reencrypt=True));write(R/'FREE_PRICE1077.json',dict(machines=prices,scope='Synthetic-only10second engineering price probes; a cap gives no completed-domain price or rejection credit. Production free calls frozen30seconds.'))
 clock('new_engine_controls_complete');checkpoint('new naming engines match all14 fixed identity sets;42 semantic faults miss')
 write(R/'IMPLEMENTATION1077.json',dict(before_any_new_plant=True,build=read(R/'BUILD1077.json'),binaries=[pin(G/p)for p in ['free','affine','identity']],sources=[pin(p)for p in [ROOT/'scripts/fm1077_recipe.hpp',*sorted((ROOT/'scripts').glob('fm1077*.py')),*sorted((ROOT/'scripts').glob('fm1077*.cpp'))]],selector=pin(ROOT/'scripts/fm1077_readability.py'),selector_table=pin(ROOT/'generated/ec1075/readability27.npy'),budget=pin(R/'BUDGET_BEFORE_PLANTS1077.json'),controls=pin(R/'NEW_ENGINE_CONTROLS1077.json'),recipe_q_fold_proof='ForAQ82/AT82/ABIT82/AQ41/DTRI,resetq:x->x+q and sigma_a,b give sigma_a,b composed resetq=sigma_a,b+a*q. Full6806-map run may useq0 with83paid-key multiplicity. Identity-only controls disable quotient. For all free naming, sigma composed anypaidreset is arbitrary; reset0 canonical. Other affine resets retained exactly.',reset_domain_proof='RAILPAIR keys are24independent pair flips; WALL9 keys vary first9perm and last5ofsecond9block with rank=rank0+9!*rank1<2^24; WALL81/WALL82 fixed prefix plus11site lex suffix with rank<2^24; FOLDA81 even11site suffix with lexrank//2<2^24. Exact lex-min completion bounds prune only impossible ranks. All unobserved variable entries completed and everypaidkey retained. Small reset groups use exact83point first2/3image index and right-generator transitions.'))
 checkpoint('freeze qualified production implementation before fresh plants')
if __name__=='__main__':main()
