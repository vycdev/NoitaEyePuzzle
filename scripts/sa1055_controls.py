from sa1055_common import *
from sa1055_physical import encrypt,decode,maps
from sa1055_run import call

def text_tree(rng):
 pt=[[rng.randrange(27)for _ in range(n)]for n in L]
 for j in range(1,9):
  k=max(range(j),key=lambda k:target_lcp(k,j));n=target_lcp(k,j);pt[j][:n]=pt[k][:n]
 return pt

def canonical(rule):return [12]*6 if rule=='H2'else [3]*3+[4]*3 if rule=='H3'else [13]*6 if rule=='B3'else [16]*6 if rule=='L1'else [27]*6

def oracle_decode(ct,w,q,rule,a,n):
 tt=decode(ct,w,q,rule,a,n)
 if tt is None:return None
 if any(tt[0][k]!=tt[1][k]for k in range(min(2,len(tt[0]),len(tt[1])))):return None
 return tt

def main():
 t=time.monotonic();clock('stage1_controls_before');rows=[];truths=[];faults=[];prices=[]
 for ri,rule in enumerate(RULES):
  rr=[]
  for i in range(12):
   rng=random.Random(1055010000+100*ri+i);n=5;a=2;w=[rng.randrange(a)for _ in range(6)];q=list(range(n));rng.shuffle(q);pt=[[rng.randrange(a)for _ in range(4+i%2)]for _ in range(2)];pt[1][:2]=pt[0][:2];ct=encrypt(pt,w,q,rule,a,n)
   if i%4==3:ct[1][-1]=(ct[1][-1]+1)%n
   cr=[row[:i%3]for row in pt];p=dict(n=n,a=a,rule=rule,ct=ct,cr=cr,cap=30,seed=1055011000+100*ri+i,mode=1,domain=[a]*6)
   oracle=set()
   for ww in itertools.product(range(a),repeat=6):
    for qq in itertools.permutations(range(n)):
     tt=oracle_decode(ct,ww,list(qq),rule,a,n)
     if tt is not None and all(row[:len(r)]==r for row,r in zip(tt,cr)):
      assert encrypt(tt,ww,list(qq),rule,a,n)==ct
      oracle.add((ww,qq,tuple(map(tuple,tt))))
   result,found,best=call(f'control_{rule}_{i}',p,False);actual={(tuple(z['w']),tuple(z['q']),tuple(map(tuple,z['text'])))for z in found};assert actual==oracle,('REDUCED_SET_MISMATCH',rule,i,len(actual),len(oracle))
   rr.append(dict(case=i,oracle_keys=len(oracle),engine_keys=len(actual),equal=True,call=result))
  rows.append(dict(rule=rule,sets=rr));print('reduced controls pass',rule,flush=True)
  for i in range(4):
   rng=random.Random(1055020000+100*ri+i);w=[rng.randrange(27)for _ in range(6)];q=list(range(83));rng.shuffle(q);pt=text_tree(rng);ct=encrypt(pt,w,q,rule,27);cr=[r[:v]for r,v in zip(pt,OPEN)];p=dict(rule=rule,ct=ct,cr=cr,cap=10,seed=1055021000+100*ri+i,mode=2,domain=[v+1 for v in w],q=q)
   result,ww,best=call(f'truth_{rule}_{i}',p,False);assert len(ww)==1 and ww[0]['text']==pt,('TRUTH',rule,i)
   truths.append(dict(rule=rule,case=i,characters=1027,call=result))
   if i==0:
    bad=[r[:]for r in pt];bad[-1][-1]=(bad[-1][-1]+1)%27
    pp=dict(p,mode=3,candidate_text=bad);r,_,_=call(f'fault_corrupt_{rule}',pp,False);acceptance=json.loads(Path(r['output']['path']).read_text().splitlines()[0]);assert not acceptance['accepted'];faults.append(dict(rule=rule,fault='corrupted_text',caught=True,call=r))
    dup=q[:];dup[0]=dup[1];r,ww,_=call(f'fault_duplicate_{rule}',dict(p,q=dup),False);assert not ww;faults.append(dict(rule=rule,fault='duplicate_naming',caught=True,call=r))
    bad=[r[:]for r in pt];bad[1][0]=(bad[1][0]+1)%27;badct=encrypt(bad,w,q,rule,27)
    pp=dict(p,ct=badct,cr=[[]for _ in pt],mode=3,candidate_text=bad);r,_,_=call(f'fault_equality_{rule}',pp,False);acceptance=json.loads(Path(r['output']['path']).read_text().splitlines()[0]);assert not acceptance['accepted'];faults.append(dict(rule=rule,fault='broken_shared_opening_equality',caught=True,call=r))
  rng=random.Random(1055030000+ri);pt=text_tree(rng);q=list(range(83));rng.shuffle(q);w=[rng.randrange(27)for _ in range(6)];ct=encrypt(pt,w,q,rule,27)
  p=dict(rule=rule,ct=ct,cr=[[]for _ in pt],cap=3,seed=1055031000+ri,domain=canonical(rule));result,_,_=call(f'price_{rule}',p);props=result['summary']['proposals'];assert props>0
  prices.append(dict(rule=rule,proposals=props,seconds=result['summary']['seconds'],seconds_per_million=result['summary']['seconds']*1e6/props,call=result));print('price',rule,prices[-1]['seconds_per_million'],flush=True)
 write(R/'CONTROLS1055.json',dict(status='PASS',reduced_sets_per_rule=12,total_sets=72,sets=rows,full_size_truths_per_rule=4,truths=truths,faults=faults,clarification='Complete reduced nominal key/naming/text sets validate the exact physical engine and acceptance, not stochastic completeness. Supplied-key truths and price texts are random equality-tree development controls, not natural-fork plants.'))
 ordered=sorted(prices,key=lambda r:(r['seconds_per_million'],RULES.index(r['rule'])));keep=[r['rule']for r in ordered[:3]];forecast=3*(2*120+4*600+4*60+4*300+4*60)/60
 if forecast>110:keep=keep[:2]
 write(R/'PRICE1055.json',dict(status='PRICED_ALL6',rows=prices,kept=keep,forecast_three_machine_minutes=forecast,decision='Keep two cheapest passing rules because three-arm Stage2/3 including possibleR48 exceeds110machine minutes.',per_kept_stage23_machine_minutes=(2*120+4*600+4*60+4*300+4*60)/60))
 charge('controls_and_price',time.monotonic()-t);clock('stage1_controls_complete',kept=keep)
if __name__=='__main__':main()
