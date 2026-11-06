"""Independent bank-difference proof, serialized tables, and null seed replay."""
from ph1102_common import *
def main():
 clock('stage5_theory_before');cat=read(R/'CATALOGUE1102.json');members=read(ROOT/cat['members']['path']);banks={};seen=0
 with (ROOT/cat['complete_tables']['path']).open() as f:
  for ent,line in zip(members,f,strict=True):
   stored=json.loads(line);assert stored['member']==ent['member'];T=stored['table'];assert hashlib.sha256(canon(T).encode()).hexdigest()==ent['table_sha256'];m=ent['member'];B=set(m['bank']);bank=tuple(m['bank']);banks[bank]=m['geometry'];assert not B&{(x+60)%83 for x in B};assert not set(T[4][66])&set(T[4][126]);seen+=1
 # Complete reduced algebra: exactly which two-long-gap geometries admit60.
 geometries=[]
 for a,b in itertools.combinations(range(27),2):
  gaps=[3+int(j in [a,b]) for j in range(27)];B=[sum(gaps[:j]) for j in range(27)];overlap=set(B)&{(x+60)%83 for x in B};distance=min(b-a,27-b+a);assert bool(overlap)==(distance<=6);geometries.append(dict(pair=[a,b],cyclic_gap_index_distance=distance,admits_lag60=bool(overlap),witness=min(overlap) if overlap else None))
 gp=G/'bank_lag60_geometry.json';write(gp,dict(rows=geometries))
 # Recheck the already-sealed synthetic F/F2 site witness independently.
 design=read(R/'F2_1102.json')['design'];d=read(ROOT/design['artifact']['path']);T=d['complete_tables'];schedule=d['public_clock_schedule'];assert all(row==[schedule[b][t]+a for a in range(27)] for b,body in enumerate(T) for t,row in enumerate(body));assert all(not set(a)&set(b) for row in T for a,b in zip(row,row[1:]));assert set(x for body in T for row in body for x in row)==set(range(83));assert 0 in T[4][30] and 0 in T[2][31] and 27 in T[4][66] and 27 in T[4][126];assert all(T[b][t]==T[c][t] for b,c,f in TREE for t in range(f))
 write(R/'F2_THEORY1102.json',dict(status='PASS',F2='E3[66]=E3[126]=1; zero-based opener-stripped body, difference60mod83.',catalogue_members_certified=seen,seven_bank_geometries=len(banks),proof='At66and126 each phase is already constant and each body chart is the same fixed permutation. It preserves intersection emptiness. Thus occupied-set intersection is empty exactly when B and B+60 are disjoint. Each frozen bank has25gaps3and2gaps4; cyclic distance between the long-gap indices is>=7. A site difference60 is equivalent to the complementary difference23. A23arc must comprise exactly7gaps, including both4gaps; this is possible iff their cyclic index distance<=6. Therefore all seven frozen banks forbid60. Phase choices, tail chart and early static transpositions cannot repair that same-body difference.',all_351_geometries=351,admit_60=sum(x['admits_lag60'] for x in geometries),forbid_60=sum(not x['admits_lag60'] for x in geometries),geometry_details=pin(gp),next_scope='The162close-long-gap banks are rule-level ideas only. No natural-source screen, price pilot, recovery gate, Eye unary call or Eye naming run under them was started. Existing full3511094keys remain historically F-dead because their clocks were common; a new phase/chart design still needs bothFandF2screens.',synthetic_F_F2_witness_verified=True,serialized_complete_tables_checked=seen))
 seal=read(R/'EYE_NULL_INPUT_SEAL1102.json');parent=read(ROOT/seal['parent']['path'])['ciphertext'];rows=[]
 for q in seal['nulls']:
  cert=read(ROOT/q['certificate']['path']);rng=random.Random(q['seed']);accepted=None;rejections=[]
  for attempt in range(10000):
   child=[r[:] for r in parent]
   for b,start,end in cert['runs']:
    blocks=[parent[b][t:min(t+4,end)] for t in range(start,end,4)];rng.shuffle(blocks);child[b][start:end]=[x for block in blocks for x in block]
   reason='boundary_double' if any(a==b for row in child for a,b in zip(row,row[1:])) else 'rename_or_unchanged' if pattern(sum(parent,[]))==pattern(sum(child,[])) else 'too_few_changes' if sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[])))<30 else None
   if reason:rejections.append(dict(attempt=attempt,reason=reason));continue
   accepted=child;assert attempt==cert['attempt'] and rejections==cert['rejections'];break
  assert accepted==read(ROOT/q['input']['path'])['ciphertext'];rows.append(dict(i=q['i'],seed=q['seed'],attempt=attempt,exact_packet_and_rejection_replay=True))
 write(R/'NULL_SEED_REPLAY1102.json',dict(status='PASS',rows=rows,production_null_generator_not_imported=True,qualification='Literal block replay uses the sealed fixed intervals, whose preservation was independently checked by the scalar recount. No naming search or extra unary census.'))
 clock('stage5_theory_complete',serialized_tables=seen,null_replays=len(rows))
if __name__=='__main__':main()
