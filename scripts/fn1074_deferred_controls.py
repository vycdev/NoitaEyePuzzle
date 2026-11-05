from fn1074_deferred_solver import *
def main():
 clock('deferred_controls_before');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fn1074_deferred.cpp'),'-o',str(G/'deferred')],check=True);rows=[]
 for mi,model in enumerate(MODELS):
  tiny=[]
  for j in range(2):
   n=7;a=3;rng=random.Random(1074600000+mi*100+j);K=sizes(model,n)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(n)];pt=[[rng.randrange(a)for _ in range(13)],[rng.randrange(a)for _ in range(11)]];ct,_=encode(model,key,pt,n=n,a=a);assert ct==physical(model,key,pt,n)
   oracle=[]
   for u in range(K):
    for v in range(K):
     for q in range(n):
      kk=[u,v,q];text=literal_decode(model,kk,ct,n,a)
      if text is not None:
       assert physical(model,kk,text,n)==ct;oracle.append(kk)
   out,c=solve(model,ct,f'deferred_tiny_{model}_{j}',n=n,a=a,framed=False);assert out['keys']==oracle;(G/f'outputs/deferred_tiny_oracle_{model}_{j}.json').write_text(canon(oracle));tiny.append(dict(call=c,oracle_keys=len(oracle),full_key_domain=domain(model,n)))
  rng=random.Random(1074610000+mi);K=sizes(model)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];pt,ct,source,facts=makeplant(model,key,11,1074620000+mi);assert literal_decode(model,key,ct)==pt and physical(model,key,pt)==ct;out,price=solve(model,ct,'deferred_price_'+model);assert key in out['keys']or out['status']=='STRUCTURE_REJECTED'and not facts['pass']
  bad=copy.deepcopy(ct);bad[1][0]=(bad[1][0]+1)%83;o,opening=solve(model,bad,'deferred_wrong_open_'+model);assert o['status']=='STRUCTURE_REJECTED';bad=copy.deepcopy(ct);bad[0].pop();o,framing=solve(model,bad,'deferred_wrong_frame_'+model);assert o['status']=='STRUCTURE_REJECTED'
  wrong=[(key[0]+1)%K,key[1],key[2]];assert literal_decode(model,wrong,ct)is None
  rows.append(dict(model=model,status='PASS',tiny=tiny,full_size_roundtrip_characters=sum(L),full_key=key,price=price,faults=dict(opening=opening,framing=framing,wrong_clock='Independent literal decode rejects u+1'),engineering_facts=facts));print('DEFERRED_CONTROL',model,'PASS',flush=True)
 write(R/'DEFERRED_CONTROLS1074.json',dict(status='PASS',models=rows));clock('deferred_controls_complete');checkpoint('all eight deferred recipe controls and prices')
if __name__=='__main__':main()
