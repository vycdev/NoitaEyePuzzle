"""Independent key oracles and literal public-action-word reachability proof."""
from bk1184_common import *
from bk1184_controls import brute
def reach(m,H):
 B=set(m['bank']);S=B;layers=[sorted(B)];bad=[]
 for d in range(1,H):
  # Independent inverse-preimage test, rather than the compiled forward fill.
  S={y for y in range(m['n']) if any(any(m['actions'][v][x]==y for x in S) for v in (0,1))};layers.append(sorted(S))
  if not B&S:bad.append(d)
 return bad,layers
def main():
 m=host('TOPDECK');bad,layers=reach(m,max(L));wordchecks=0
 for d in range(9):
  exact=set()
  for word in itertools.product((0,1),repeat=d):
   values=list(m['bank'])
   for v in word:
    old=values[:];values=[m['actions'][v][x] for x in old]
   exact.update(values);wordchecks+=1
  assert sorted(exact)==layers[d]
 write(R/'BANK_GUARD_THEORY1184.json',dict(host='TOPDECK',before_random_or_Eye_values=True,forbidden_lags=bad,reachable_layers=layers,independent_literal_action_words=wordchecks,theorem='At any cell state D is bijective. The readbank at distance d is D(U_word(B)). S0=B; S[d+1]=U0(S[d]) union U1(S[d]) is the exact union over all binary action words. If B intersects S[d] trivially, two glyphs at distance d cannot agree, for every naming, h and text. Allowing all bitwords is a relaxation of reusable h, so disjointness is still sound. No disjointness converse is claimed.',scope='Necessary impossibility certificates only. Firstdeath still requires exact prefix solver/bisection. L2branch lookahead unchanged; no language or source filter. Public action proof, not fitted to any ciphertext.'))
 rows=[]
 for v in read(R/'CONTROLS1184.json')['rows']:
  if v['L']!=2:continue
  op=ROOT/v['result']['output']['path'];ip=G/'inputs'/op.name;x=read(ip);expected=brute(x['model'],x['ct']);rows.append(dict(tag=f'guard_regression_{v["kind"]}_{v["case"]}',spec=x|dict(seconds=29,guard_engine=True),expected=sorted(expected),kind='base_regression'))
 n=7;C=[(x+1)%n for x in range(n)];tau=list(range(n));tau[1],tau[4]=tau[4],tau[1];mm=dict(name='GUARD_TINY',kind=1,n=n,A=2,bank=[0,3],actions=[C,[tau[x] for x in C]])
 for i in range(6):
  rng=random.Random(1184002000+i);sig=list(range(n));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(2)];pt=[[rng.randrange(2) for _ in range(4+i%3)]];ct=encode(mm,pt,sig,h)
  if i==3:ct=[[0,0]]
  if i==4:ct=[[0,1,0]]
  if i==5:ct=[[rng.randrange(n) for _ in range(6)]]
  expected=brute(mm,ct);rows.append(dict(tag=f'guard_tiny_{i}',spec=dict(model=mm,ct=ct,enumerate=True,lookahead=2,guard_engine=True),expected=sorted(expected),kind='guard_reduced'))
 write(sys.argv[1],dict(rows=rows))
if __name__=='__main__':main()
