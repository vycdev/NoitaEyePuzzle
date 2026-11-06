"""Exact rule-table test for the cross-body neighbouring-clock glyph motif.

This module reads no Eye packet. F is existential: two different bodies have
an equal glyph at local clocks t and t+1, with both clocks below49. A legal
free glyph naming is a bijection. F is therefore possible iff the occupied
site sets at some such pair intersect. A shared site supplies source ranks
and any glyph naming; an empty intersection forbids the pair for every text.
"""
from ud1100_models import *
from ud1100_checker import physical,scalar_candidates

def unary_screen(table,horizon=49):
 masks=[[sum(1<<x for x in row) for row in body[:horizon]] for body in table]
 for b in range(len(masks)):
  for c in range(len(masks)):
   if b==c:continue
   for t in range(min(horizon-1,len(masks[b]),len(masks[c])-1)):
    both=masks[b][t]&masks[c][t+1]
    if both:
     x=(both&-both).bit_length()-1
     return dict(admits_F=True,body=b,other_body=c,clock=t,other_clock=t+1,site=x,ranks=[table[b][t].index(x),table[c][t+1].index(x)])
 return dict(admits_F=False)

def reduced():
 rng=random.Random(1100020000);rows=[];namings=0;choices=0
 for i in range(240):
  n=4+i%3;A=1+rng.randrange(n-1);bodies=2+i%2;h=3+i%3;bank=rng.sample(range(n),A);table=[]
  for b in range(bodies):
   chart=list(range(n));rng.shuffle(chart);phase=rng.randrange(n);speed=1+rng.randrange(n-1)
   table.append([[chart[(x+phase+speed*t)%n] for x in bank] for t in range(h)])
  screen=unary_screen(table,h);exhaustive=False;permutations=0;count=0
  # Literal encoder enumerates every naming and every pair of source ranks
  # at every eligible coordinate. It never calls the screen or set checker.
  for sigma in itertools.permutations(range(n)):
   permutations+=1
   for b in range(bodies):
    for c in range(bodies):
     if b==c:continue
     for t in range(h-1):
      for a in range(A):
       for z in range(A):
        count+=1
        if sigma[table[b][t][a]]==sigma[table[c][t+1][z]]:exhaustive=True
  # Third calculation uses the independent scalar fixed-glyph-site checker.
  fake=dict(n=n);checker=False
  for b in range(bodies):
   for c in range(bodies):
    if b!=c:
     for t in range(h-1):checker|=bool(scalar_candidates(fake,table,[(b,t),(c,t+1)]))
  assert screen['admits_F']==exhaustive==checker
  namings+=permutations;choices+=count;rows.append(dict(case=i,n=n,A=A,bodies=bodies,horizon=h,admits_F=exhaustive,all_namings=permutations,all_source_pair_choices=count))
 p=G/'screen_reduced.json';write(p,dict(rows=rows));return dict(members=len(rows),disagreements=0,all_namings=namings,literal_pair_encodings=choices,admit=sum(r['admits_F'] for r in rows),forbid=sum(not r['admits_F'] for r in rows),details=pin(p),seed=1100020000)

def full_plants():
 rng=random.Random(1100021000);rows=[]
 for admit in [True,False]:
  for i in range(4):
   bank=member('REED16',i)['bank'];table=[]
   # An intentionally different synthetic rule: body4 is phase+1 when
   # admitting F. This is a proof control, not an Eye fit or a new gate.
   for b,length in enumerate(L):table.append([[(x+t+(admit and b==4))%83 for x in bank] for t in range(length)])
   result=unary_screen(table);assert result['admits_F']==admit
   pt=[[rng.randrange(27) for t in range(length)] for length in L];sig=list(range(83));rng.shuffle(sig)
   if admit:
    w=result;pt[w['body']][w['clock']]=w['ranks'][0];pt[w['other_body']][w['other_clock']]=w['ranks'][1]
   ct=[[sig[table[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(pt)]
   from ud1100_motif import motif_witnesses
   assert bool(motif_witnesses(ct))==admit
   # Supplied legal naming certifies every unary occurrence, not just F.
   pos={y:x for x,y in enumerate(sig)};assert all(pos[y] in table[b][t] for b,row in enumerate(ct) for t,y in enumerate(row))
   p=G/f'controls/screen_{"admit" if admit else "forbid"}_{i}.json';write(p,dict(seed=1100021000,order=(0 if admit else 4)+i,bank=bank,body4_phase=int(admit),plaintext=pt,naming=sig,ciphertext=ct,rule_tables=table,screen=result))
   rows.append(dict(admits_F=admit,case=i,all_unary_facts_sat=True,planted_F_present=bool(motif_witnesses(ct)),screen=result,artifact=pin(p)))
 return rows

def families():
 rows=[]
 for name,size in zip(NAMES,SIZES):
  keys=range(size) if size<=1024 else [0];results=[];minimum_gap=83
  for key in keys:
   m=member(name,key);table=[[sites(m,b,t) for t in range(49)] for b in range(9)];ind=physical(m,[[0]*49 for _ in range(9)]);assert ind==table
   s=unary_screen(table);assert not s['admits_F'];B=set(m['bank']);assert not (B&{(x+1)%83 for x in B});minimum_gap=min(minimum_gap,min((y-x)%83 for x in B for y in B if x!=y));results.append(dict(key=key,admits_F=False))
  if name=='OCTAVE24':
   proof='All24hiddenbits occur only in the tail chart shift after t>=49; bank and q=t before49 do not depend on key. Thus all2^24keys have the same prefix rule tables. These have B intersection(B+1)=empty.'
  else:proof='Every finite member enumerated. Prefix output tables are common across bodies and equal B+t. All cyclic bank gaps>=2, hence B intersection(B+1)=empty. No different-body adjacent-clock pair can emit equal glyphs.'
  rows.append(dict(family=name,members=size,member_tables_checked=len(results),admitting_members=0,minimum_cyclic_gap=minimum_gap,status='CANNOT_EMIT_F',wording='cannot emit a property the eyes have',proof=proof))
 return rows

def main():
 clock('stage2_before');pushed(R/'FACT1100.json');r=reduced();plants=full_plants();rows=families()
 write(R/'UNARY_SCREEN1100.json',dict(status='PASS',F=read(R/'FACT1100.json')['F'],rule='Existential intersection of occupied site sets at different bodies and neighbouring public clocks before49; arbitrary shared bijective glyph naming and arbitrary source ranks. No Eye input read by screen.',theorem='Necessity: equal glyphs have identical preimages under the common bijection, so the site is in both banks. Sufficiency: choose a shared site and its source rank in each table, any bijection and arbitrary other source letters. These realize F. Empty all pairs is exact impossibility for F, not a likelihood or solver-budget claim.',reduced=r,full_size_plants=plants,families=rows,code=pin(Path(__file__)),models=pin(ROOT/'scripts/ud1100_models.py'),Eye_sweeps_authorized=False,conditional_scope='All listed normalized finite rules under opener-stripped933 framing, per-body clock0reset, shared27source-site bank, and common identity charts before49. Occupied-site property ignores A27 source order. Reframing or phase/body-chart changes require a fresh premise check.',OCTAVE24_factorized=True))
 clock('stage2_complete',random_reduced=240,disagreements=0,full_size_plants=8,excluded_families=len(rows));checkpoint('stage2 prove exact unary motif screen and exclude all13 queued designs')
if __name__=='__main__':main()
