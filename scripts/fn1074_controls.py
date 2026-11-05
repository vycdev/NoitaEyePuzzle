from fn1074_solver import *
from fn1074_sources import makeplant

def main():
 clock('stage1_controls_before');rows=[];forecast=[]
 shutil.copyfile(ROOT/'generated/m84_1073/books/TRAIN11.txt',G/'books/A27_11.txt')
 for m,model in enumerate(MODELS):
  rng=random.Random(1074100000+m);K=sizes(model,7)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(7)];pt=[[rng.randrange(3)for _ in range(n)]for n in [13,11]];naming=list(range(7));rng.shuffle(naming);ct=named_encode(model,key,pt,naming,7)
  packet='2\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
  oracle=json.loads(subprocess.check_output([str(G/'tiny'),str(m),'7','3'],input=packet,text=True));out,call=solve(model,ct,'tiny_'+model,n=7,a=3,limit=200000,framed=False)
  actual=sorted([s['key']+s['inverse']for s in out['solutions']]);assert out['status']=='COMPLETE'and actual==sorted(oracle),(model,len(actual),len(oracle))
  affine,acall=solve(model,ct,'tiny_affine_'+model,kind='affine',n=7,a=3,framed=False)
  expected=[]
  for z in oracle:
   u,v,q,*iv=z
   for aa in range(1,7):
    for bb in range(7):
     if all(iv[y]==pow(aa,-1,7)*(y-bb)%7 for y in range(7)):expected.append([aa,bb,u,v,q])
  assert affine['keys']==sorted(expected)
  K=sizes(model)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];plain,rank,source,facts=makeplant(model,key,11,1074110000+m);naming=list(range(83));rng.shuffle(naming);ct=[[naming[x]for x in r]for r in rank];iv=[naming.index(y)for y in range(83)];s=dict(key=key,inverse=iv);assert decode_solution(model,ct,s)==plain
  wrong=copy.deepcopy(ct);wrong[1][0]=(wrong[1][0]+1)%83;bad,bc=solve(model,wrong,'wrong_open_'+model);assert bad['status']=='STRUCTURE_REJECTED'
  wrong=copy.deepcopy(ct);wrong[0]=wrong[0][1:];bad,fc=solve(model,wrong,'wrong_frame_'+model);assert bad['status']=='STRUCTURE_REJECTED'
  wrongkey=[(key[0]+1)%K,*key[1:]];assert literal_decode(model,wrongkey,rank) is None
  # The per-letter marginal union is necessary, not independent evidence.
  ds=[set(range(83))for _ in range(83)];sizes_per_letter=[]
  for row in ct:
   for t,y in enumerate(row):
    poss=set(emit(model,key,t,p,a)for p in range(83)for a in range(27));sizes_per_letter.append(len(poss));ds[y]&=poss
  f=dict(model=model,key=key,mean_allowed_fraction=sum(sizes_per_letter)/len(sizes_per_letter)/83,mean_marginal_bits=sum(math.log2(83/z)for z in sizes_per_letter)/len(sizes_per_letter),domain_sizes=[len(d)for d in ds],unary_information_bits=sum(math.log2(83/len(d))for d in ds),independent_rank_product_log2=sum(math.log2(len(d))for d in ds),naming_bits=math.lgamma(84)/math.log(2),independence_warning='Letters constrain the same83variables; bits cannot be added as independent evidence. Unary rank-product ignores all-different/binary edges and is an upper bound, not a survivor estimate.');forecast.append(f)
  priced,pc=solve(model,ct,'price_free_'+model);priced_a,pa=solve(model,ct,'price_affine_'+model,kind='affine');rows.append(dict(model=model,tiny_n=7,tiny_all_namings=math.factorial(7),tiny_clock_keys=domain(model,7),oracle_solutions=len(oracle),free_call=call,affine_call=acall,full_supplied_key_roundtrip=True,characters=sum(L),faults=dict(wrong_opening=bc,wrong_framing=fc,wrong_clock_part='Independent literal inverse returns None'),free_price=pc,affine_price=pa,free_status=priced['status'],affine_status=priced_a['status']))
  print('CONTROL',model,'PASS','free',priced['status'],'affine_s',pa['seconds'],flush=True)
 write(R/'CONTROLS1074.json',dict(status='PASS',models=rows,oracle=pin(ROOT/'scripts/fn1074_tiny.cpp'),solver=pin(ROOT/'scripts/fn1074_free.cpp'),affine=pin(ROOT/'scripts/fn1074_affine.cpp')))
 write(R/'FORECAST1074.json',dict(lead_forecast_bits_per_letter=1.6,independent_model_expected_survivors_log2=math.lgamma(84)/math.log(2)-1027*math.log2(83/28),plants=forecast,warning='Naive expected surviving namings is only the invalid independent-letter forecast to be checked; repeated variables and source-rank imbalance violate it. Exact solver measurements take priority.'))
 clock('stage1_controls_complete');checkpoint('exact tiny oracles and marginal naming forecast')
if __name__=='__main__':main()
