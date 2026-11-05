"""Pre-affine-plant exact3point FOLDMOB qualification and synthetic price."""
from fm1077_solver import *
def packet(ct):return str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
def main():
 clock('fold3point_qualification_start');assert not(R/'FOLDMOB_affine_pilot_INPUT_SEAL1077.json').exists()
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fm1077_affine_v2.cpp'),'-o',str(G/'affine_v2')],check=True);rows=[]
 for i,(aa,bb)in enumerate([(2,7),(5,19),(31,80),(82,3)]):
  rng=random.Random(1077030000+i);key=rng.randrange(DOMAINS['FOLDMOB']);pt=[[rng.randrange(27)for _ in range(n)]for n in L]
  for r in pt:r[:3]=[4,17,5]
  ct=physical('FOLDMOB',key,pt);assert len(set(ct[0][:3]))==3 and 82 not in ct[0][:3];sig=[(aa*y+bb)%83 for y in range(83)];named=[[sig[y]for y in r]for r in ct]
  op1=G/'outputs'/f'fold3point_oracle{i}.json';op2=G/'outputs'/f'fold3point_new{i}.json'
  p=subprocess.run([str(G/'affine'),'FOLDMOB',str(DOMAINS['FOLDMOB']),'120','100000','1'],input=packet(ct),text=True,capture_output=True,timeout=125,check=True);old=json.loads(p.stdout);write(op1,old)
  p=subprocess.run([str(G/'affine_v2'),'FOLDMOB',str(DOMAINS['FOLDMOB']),'120','100000','0',str((aa-1)*83+bb)],input=packet(named),text=True,capture_output=True,timeout=125,check=True);new=json.loads(p.stdout);write(op2,new)
  expected={(w['key'],tuple(map(tuple,w['text'])))for w in old['witnesses']};actual={(w['key'],tuple(map(tuple,w['text'])))for w in new['witnesses']};assert old['status']==new['status']=='COMPLETE'and actual==expected and any(w['key']==key and w['text']==pt for w in new['witnesses'])
  for w in new['witnesses']:assert physical('FOLDMOB',w['key'],w['text'],sig)==named
  rows.append(dict(seed=1077030000+i,affine=[aa,bb],supplied_key=key,whole_reset_domain=DOMAINS['FOLDMOB'],equal_complete_witness_sets=True,witnesses=len(actual),oracle=pin(op1),optimized=pin(op2),nonempty_branch=True))
 # Full6806map price on the historical synthetic input, without any gate credit.
 ct=read(ROOT/'generated/ec1075/FOLDMOB/gate/plant_0.json')['ciphertext'];ip=G/'inputs/price_affine_v2_FOLDMOB.txt';ip.write_text(packet(ct));tick=time.monotonic();p=subprocess.run([str(G/'affine_v2'),'FOLDMOB',str(DOMAINS['FOLDMOB']),'120','100000'],input=packet(ct),text=True,capture_output=True,timeout=125,check=True);obj=json.loads(p.stdout);op=G/'outputs/price_affine_v2_FOLDMOB.json';write(op,obj);seconds=time.monotonic()-tick;call=dict(machine='FOLDMOB',label='price_affine_v2_FOLDMOB',mode='affine',cap=120,n=83,a=27,fault=0,seconds=seconds,status=obj['status'],witnesses=len(obj['witnesses']),input=pin(ip),output=pin(op),binary=pin(G/'affine_v2'))
 with(G/'CALLS1077.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 old=read(G/'outputs/price_affine_FOLDMOB.json');actual={(w['key'],tuple(w['affine']),tuple(map(tuple,w['text'])))for w in obj['witnesses']};assert all((w['key'],tuple(w['affine']),tuple(map(tuple,w['text'])))in actual for w in old['witnesses'])
 write(R/'FOLD3POINT_CONTROLS1077.json',dict(cases=rows,price=call,prior_capped_price=pin(G/'outputs/price_affine_FOLDMOB.json'),all_prior_found_witnesses_retained=True))
 write(R/'FOLDMOB_AFFINE_IMPLEMENTATION1077.json',dict(before_any_affine_plant=True,machine='FOLDMOB',mode='affine',binary=pin(G/'affine_v2'),source=pin(ROOT/'scripts/fm1077_affine_v2.cpp'),controls=pin(R/'FOLD3POINT_CONTROLS1077.json'),solver_consumer=pin(ROOT/'scripts/fm1077_solver.py'),campaign=pin(ROOT/'scripts/fm1077_campaign.py'),proof='PGL2(F81)acts sharply3transitively on82points. For numeric first3labels distinct and below82, source first3are0..25. Enumerate26^3source triples, retain distinct physical coordinates x0=r_a,x1=U_a(r_b),x2=U_a(U_b(r_c)). IndexT_x maps(0,1,infinity)to(x0,x1,x2), andT_y to numeric first3labels. Unique reset=T_y composed inverseT_x. Its basis images index one of all531360paid resets. Every legal reset has exactly one decoded source triple, so the candidate enumeration is complete without duplicates. Other prefixes use the unchanged full531360reset scan. All other machines, selector, source, null law, budgets and grading unchanged.',stage='Synthetic-only pre-affine-plant exact acceleration; free-naming engine untouched.'))
 clock('fold3point_qualification_complete',price_seconds=seconds,status=obj['status']);checkpoint('qualify exact3point FOLDMOB affine acceleration before its plants')
if __name__=='__main__':main()
