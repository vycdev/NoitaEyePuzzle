from naming951_native import *
from naming951_model import physical

def main():
 e=Engine();ind=Independent();rng=random.Random(951200100);rows=[];faults=[]
 for ri,rule in enumerate(RULES):
  for fi,family in enumerate(FAMILIES):
   clock('stage2_exact_'+rule+'_'+family);menu=read(G/f'menu_{family}.json');h=menu[(ri*173+fi*19)%len(menu)]['map'];w=[rng.randrange(2)for _ in range(6)];pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=ind.encrypt(pt,w,h,rule);maps=[h,menu[(ri*173+fi*19+1)%len(menu)]['map']];allhits=[]
   for mi,hh in enumerate(maps):
    inv=[hh.index(c)for c in range(83)];canonct=[[inv[x]for x in b]for b in ct];expected=[]
    for word in itertools.product(range(2),repeat=6):
     got,ds=ind.decode(ct,list(word),hh,rule);brute,dp=physical(27,rule,canonct,list(word)+[1,0],True);assert got==brute and ds==dp
     if got is not None:
      expected.append(dict(word=list(word),plaintext=got));assert ind.encrypt(got,list(word),hh,rule)==ct
    labels=[[r,1,0]for r in range(720)];found=e.one(canonct,labels,rule,[-1]*6,domain=2,cap=30);assert not found['stats']['capped'];sig=lambda hs:sorted((tuple(a['word']),digest(a['plaintext']))for a in hs)
    assert sig(found['hits'])==sig(expected),(rule,family,mi)
    filtered=e.labels(canonct,rule);fset=set(map(tuple,filtered));slow=[]
    bank=set(83*a//27 for a in range(27))
    for r,route in enumerate(ROUTES):
     initial=[p for j in route for p in range(j,83,6)];pos=[initial.index(x)for x in range(83)]
     if all((pos[body[t]]-t)%83 in bank for body in canonct for t in range(4)):slow.append([r,1,0])
    assert filtered==slow
    # Exhaustive half-open partitions including endpoints cover exact same tuples.
    shards=[]
    for lo,hi in [(0,1),(1,32),(32,63),(63,64)]:
     shard=e.one(canonct,labels,rule,[-1]*6,domain=2,cap=30,lo=lo,hi=hi);assert not shard['stats']['capped'];shards+=shard['hits']
    assert sig(shards)==sig(expected)
    allhits.append(dict(map=hh,expected=expected,engine=found))
   # Distinct predeclared naming/legality faults on a supplied full-key witness.
   if fi==0:
    if ri==0:
     bad=[[h[c]for c in b]for b in ct];wrong=physical(27,rule,bad,w+[1,0],True)[0];caught=wrong!=pt;fault='forward map used as inverse'
    elif ri==1:
     bad=h[1:]+h[:1];caught=ind.decode(ct,w,bad,rule)[0]!=pt;fault='one-slot naming shift'
    elif ri==2:
     bad=list(reversed(h));caught=ind.decode(ct,w,bad,rule)[0]!=pt;fault='opposite readout direction'
    elif ri==3:
     bad=[b[:]for b in ct];bad[8][-1]=bad[8][-2];caught=ind.decode(bad,w,h,rule)[0]is None;fault='omit last-body illegal observation'
    elif ri==4:
     bad=h[:];bad[0]=bad[1];caught=sorted(bad)!=list(range(83));fault='non-bijective naming'
    else:
     inv=[h.index(c)for c in range(83)];canonct=[[inv[x]for x in b]for b in ct];r=ROUTES.index(tuple(sorted(range(6),key=lambda j:(w[j],j))));label=[[r,1,0]];total=words(2,label,[-1]*6)
     full=e.one(canonct,label,rule,[-1]*6,domain=2);cuts=[]
     for rank in range(total):
      z=e.one(canonct,label,rule,[-1]*6,domain=2,lo=rank,hi=rank+1)
      if z['hits']:cuts.append(rank)
     caught=bool(cuts)and any(e.one(canonct,label,rule,[-1]*6,domain=2,lo=j,hi=j)['hits']!=e.one(canonct,label,rule,[-1]*6,domain=2,lo=j,hi=j+1)['hits']for j in cuts);fault='exclusive upper rank wrongly removes legal singleton'
    assert caught,(rule,fault);faults.append(dict(rule=rule,fault=fault,caught=True))
   rows.append(dict(rule=rule,family=family,tuples=128,legal=sum(len(x['expected'])for x in allhits),set_equal=True,depth_cells=128*9,warmup_census_routes=1440,rank_partitions=8));write(G/f'exactness/{rule}_{family}.json',dict(ciphertext=ct,plaintext=pt,word=w,results=allhits))
 write(R/'EXACTNESS.json',dict(rows=rows,tuples=sum(r['tuples']for r in rows),faults=faults,caught=len(faults),independent949_and_python=True,scope='A27, full83-card/nine-body packets; all64 binary words per map,2 generated maps, all720routes; fixed-h warmup census and half-open rank partitions. All three families on all six rules.'))
if __name__=='__main__':stage('stage2_exactness',main)
