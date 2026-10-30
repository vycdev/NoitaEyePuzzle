#!/usr/bin/env python3
import json, math, hashlib, subprocess, time, datetime, random, itertools, functools, pathlib, sys
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
import render682
P=pathlib.Path('results/rail_labelled_key_counts_20261030'); START=time.monotonic(); WALL=datetime.datetime.fromisoformat('2026-10-30T11:33:28+00:00')
def stamp(stage, **extra):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-WALL).total_seconds(); assert elapsed<10800
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed_seconds=elapsed,**extra))+'\n')
def save(name,x): (P/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def digest(path):return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def gitbytes(commit,path):return subprocess.check_output(['git','show',commit+':'+path])
def auth():
 paths=['results/repeat_map_delay_tension_20261030/worker661.cjs','results/repeat_map_delay_tension_20261030/reused611/constructions599.cjs','results/repeat_map_delay_tension_20261030/reused611/machines599.cjs','results/repeat_map_delay_tension_20261030/AUTHENTICATION.json','results/r63_held_out_card_20261030/KEY_COUNT.json','notes/R63_HELD_OUT_CARD_20261030.md']
 rows=[]
 for i,p in enumerate(paths):
  commit='99caea60' if i<4 else '5e91fa8c'; b=pathlib.Path(p).read_bytes(); assert b==gitbytes(commit,p);rows.append(dict(path=p,commit=commit,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
 closure=json.loads(pathlib.Path(paths[3]).read_text()); checked=[]
 for x in closure['files']:
  p=pathlib.Path(x['path']); assert p.exists() and digest(p)==x['sha256']; checked.append(x['path'])
 save('INPUTS.json',dict(inputs=rows,closure_commit=closure['commit'],closure_files_checked=len(checked),closure_paths=checked,object='83! labelled initial decks times one partial disjoint matching on each fixed rail for each named alphabet symbol, fixed S/read/delay/empty queue',rails=[list(range(0,82,2)),[i for i in range(83) if i not in range(0,82,2)]],strengths=[4,6,8],delays=[0,1,2,3],alphabets=[27,30],finite_seed_reachability='unresolved'))
def formula(n,k):
 if n<0 or k<0 or 2*k>n:return 0
 return math.factorial(n)//(math.factorial(n-2*k)*2**k*math.factorial(k))
@functools.lru_cache(None)
def rec(n,k):
 if k<0 or n<0 or 2*k>n:return 0
 if k==0:return 1
 return rec(n-1,k)+(n-1)*rec(n-2,k-1)
def alloc(k):
 # Exact integer analogue of JS Math.round(20*j/41); denominator odd, no ties.
 a=lambda j:(40*j+41)//82
 return a(k),k-a(k)
def bits(n):
 with localcontext() as c:
  c.prec=100
  return str((Decimal(n).ln()/Decimal(2).ln()).quantize(Decimal('0.000000000001'),rounding=ROUND_HALF_EVEN))
def row(k,d):
 x,y=alloc(k); a=formula(41,x)*formula(42,y); b=rec(41,x)*rec(42,y);assert a==b
 return dict(k=k,d=d,pairs=[x,y],per_rail=[str(formula(41,x)),str(formula(42,y))],action_count=str(a),action_bits=bits(a),deck_count=str(math.factorial(83)),deck_bits=bits(math.factorial(83)),totals={str(A):str(math.factorial(83)*a**A) for A in (27,30)},total_bits={str(A):bits(math.factorial(83)*a**A) for A in (27,30)})
def consume(rows):
 if len(rows)!=12 or {(r.get('k'),r.get('d')) for r in rows}!={(k,d) for k in (4,6,8) for d in range(4)}:raise ValueError('missing or duplicate cell')
 out=[]
 for r in rows:
  expected=row(r['k'],r['d'])
  if r!=expected:raise ValueError('incorrect cell')
  out.append(expected)
 return sorted(out,key=lambda r:(r['k'],r['d']))
# Recursive literal enumerator, unrelated to factorial formula.
def enum(v,k):
 if k==0:yield ();return
 if len(v)<2*k:return
 yield from enum(v[1:],k)
 for j in range(1,len(v)):
  for rest in enum(v[1:j]+v[j+1:],k-1):yield ((v[0],v[j]),)+rest
def rank(v,k,m):
 if k==0:return 0
 e=next((x for x in m if v[0] in x),None)
 if e is None:return rank(v[1:],k,m)
 j=v.index(e[1] if e[0]==v[0] else e[0]); off=rec(len(v)-1,k)+(j-1)*rec(len(v)-2,k-1)
 return off+rank(v[1:j]+v[j+1:],k-1,tuple(x for x in m if x!=e))
def unrank(v,k,r):
 if k==0:
  assert r==0;return ()
 z=rec(len(v)-1,k)
 if r<z:return unrank(v[1:],k,r)
 r-=z; block=rec(len(v)-2,k-1);j=1+r//block
 return ((v[0],v[j]),)+unrank(v[1:j]+v[j+1:],k-1,r%block)
def image(n,m):
 v=list(range(n))
 for a,b in m:v[a],v[b]=v[b],v[a]
 return tuple(v)
def tiny():
 assert formula(0,0)==formula(1,0)==1 and formula(0,1)==formula(1,1)==formula(5,-1)==0
 assert all(formula(n,1)==n*(n-1)//2 for n in range(2,11))
 assert [formula(n,3) for n in (6,7,8)]==[15,105,420]
 rows=[]
 for n in range(11):
  for k in range(n//2+1):
   seen=set(); ranks=set();count=0
   for m in enum(tuple(range(n)),k):
    im=image(n,m);r=rank(tuple(range(n)),k,m);assert unrank(tuple(range(n)),k,r)==m;seen.add(im);ranks.add(r);count+=1
   assert count==rec(n,k)==formula(n,k)==len(seen)==len(ranks) and ranks==set(range(count))
   rows.append(dict(n=n,k=k,count=count,distinct_images=len(seen),rank_bijection=True))
 a=list(enum(tuple(range(7)),3));b=list(enum(tuple(range(8)),3)); assert len({(image(7,x),image(8,y)) for x in a for y in b})==rec(7,3)*rec(8,3)==44100
 return rows

def specimens(k):
 n=83; R=[list(range(0,82,2)),[i for i in range(83) if i not in range(0,82,2)]];rng=random.Random(682000+k);counts=alloc(k)
 for case in range(128):
  selected=[];suffix=[]
  for rail,c in zip(R,counts):
   v=rail[:] if case==0 else rail[::-1] if case==1 else rng.sample(rail,len(rail))
   pairs=[tuple(v[i:i+2]) for i in range(0,len(v)-1,2)];selected+=pairs[:c];suffix+=pairs[c:]
  canonical=tuple(sorted(tuple(sorted(x)) for x in selected)); assert len(set(itertools.chain.from_iterable(selected)))==2*k
  assert all(any(a in r and b in r for r in R) for a,b in selected)
  t=image(n,selected);index=tuple((x+1)%n for x in t)
  cards=list(range(n));cards=cards[1:]+cards[:1]
  for a,b in selected:cards[a],cards[b]=cards[b],cards[a]
  assert tuple(cards)==index
  mutated=[(b,a) for a,b in reversed(selected)]; assert image(n,mutated)==t and tuple(sorted(tuple(sorted(x)) for x in mutated))==canonical
  for rail in R:
   extra=[p for p in suffix if p[0] in rail]; assert len(extra)==len(rail)//2-counts[R.index(rail)]
   used={x for p in selected+extra for x in p if x in rail};assert len(used)==2*(len(rail)//2)
  # Re-pair four unused suffix vertices; selected prefix and action stay fixed.
  if len(suffix)>=2:
   same=[p for p in suffix if p[0] in R[0]]; a,b=same[0];c,d=same[1];changed=[(a,c),(b,d)]+same[2:];assert len(set(itertools.chain.from_iterable(changed)))==2*len(changed) and image(n,selected)==t
 return 128

def main():
 stamp('start');auth();stamp('authenticated')
 expected=[row(k,d) for k in (4,6,8) for d in range(4)]; assert consume(expected)==expected
 failures={}
 def reject(name,rs):
  try:consume(rs)
  except (ValueError,KeyError,TypeError):failures[name]=True;return
  raise AssertionError(name)
 reject('missing',expected[:-1]);reject('failure_cell',[dict(expected[0],action_count='FAIL')]+expected[1:]);reject('duplicate',expected[:-1]+[expected[0]])
 for key,val in [('oriented',str(int(expected[0]['action_count'])*2)),('ordered',str(int(expected[0]['action_count'])*math.factorial(2)**2)),('wrong_rail',str(formula(40,2)*formula(42,2))),('unused_suffix',str(int(expected[0]['action_count'])*formula(37,18))),('allocation_off_by_one',str(formula(41,1)*formula(42,3))),('overlap',str(math.comb(math.comb(41,2),2)*formula(42,2)))]:reject(key,[dict(expected[0],action_count=val)]+expected[1:])
 # Exercise the actual report consumer on all rows and both alphabets before pilot.
 defs=dict(rail_sizes=[41,42],deck_size=83,alphabet_sizes=[27,30],rounding='half-even 12 decimal places')
 document=dict(status='CERTIFIED',definitions=defs,rows=expected)
 assert len(render682.render(document).splitlines())==14
 for tag,wrong in [('missing',dict(document,rows=expected[:-1])),('failure',dict(document,status='FAILED')),('double',dict(document,rows=[dict(expected[0],action_count=str(2*int(expected[0]['action_count'])))]+expected[1:]))]:
  try:render682.render(wrong)
  except ValueError:failures['renderer_'+tag]=True
  else:raise AssertionError('renderer '+tag)
 stamp('consumer_controls',mutants=failures)
 t=time.monotonic();small=tiny(); tinytime=time.monotonic()-t
 save('ORACLE_CONTROLS.json',dict(prewritten_cases={'M(0,0)':1,'M(1,0)':1,'illegal':0,'M(6,3)':15,'M(7,3)':105,'M(8,3)':420},small=small,two_rail=44100,mutants=failures,enumeration_seconds=tinytime))
 stamp('tiny_complete',elapsed=tinytime)
 t=time.monotonic(); pilot=[row(k,d) for k in (4,6) for d in range(4)]; ps={str(k):specimens(k) for k in (4,6)}
 # Actual complete consumer and planted doubling; original correct table is retained.
 candidate=[dict(x) for x in expected];candidate[0]['action_count']=str(2*int(candidate[0]['action_count']));reject('pilot_doubled_orientation',candidate);assert consume(expected)==expected
 save('PILOT.json',dict(cells=len(pilot),strengths=[4,6],specimens=ps,planted_rejected=failures['pilot_doubled_orientation'],correct_integer_retained=expected[0]['action_count'],proof='matching recurrence and extension',table_reconstruction=consume(expected)==expected))
 pilotsec=time.monotonic()-t; elapsed=(datetime.datetime.now(datetime.timezone.utc)-WALL).total_seconds(); projection=2*(pilotsec+tinytime)+1200; assert projection<5400 and elapsed+projection<10800
 save('RUNTIME_GATE.json',dict(pilot_seconds=pilotsec,tiny_seconds=tinytime,conservative_twice_remainder_plus_delivery_seconds=projection,elapsed_seconds=elapsed,pass_gate=True))
 stamp('pilot_complete',pilot_seconds=pilotsec,projection_seconds=projection)
 specimens(8); result=consume(json.loads(json.dumps(expected)));save('TABLE.json',dict(status='CERTIFIED',definitions=dict(rail_sizes=[41,42],deck_size=83,alphabet_sizes=[27,30],rounding='half-even 12 decimal places'),rows=result))
 # Rebuild from serialized definitions by a second independent recurrence and Decimal arithmetic.
 table=json.loads((P/'TABLE.json').read_text()); assert table['definitions']['rail_sizes']==[41,42]
 for r in table['rows']:
  x,y=alloc(r['k']);a=rec(41,x)*rec(42,y);assert str(a)==r['action_count'] and bits(a)==r['action_bits']
  for A in (27,30):
   z=math.prod(range(1,84))*pow(a,A);assert str(z)==r['totals'][str(A)] and bits(z)==r['total_bits'][str(A)]
 assert int(table['rows'][4]['action_count'])==5307095074717800
 save('VALIDATION.json',dict(status='CERTIFIED',small_supports=len(small),specimens_per_strength=128,oracle_agreement=True,physical_index_agreement=True,extension_and_tape_variants=True,serialized_reconstruction=True,consumer_mutants=failures,legacy_count_agreement=True,sampler_reachability='UNRESOLVED',ciphertext_observational_equivalence='UNRESOLVED'))
 (P/'TABLE.md').write_text(render682.render(table))
 save('GENERATED_MANIFEST.json',dict(generated_enumerations='none retained; exhaustively enumerated in memory',files=[]))
 stamp('main_complete')
if __name__=='__main__': main()
