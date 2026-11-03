from alph969_common import *
from alph969_source import packet,provenance
import alph969_ring as ring
import alph969_shortmodel as short
from alph969_verify import zero

def catalogue():
 rng=random.Random(969100000);checks=[]
 for alpha in ['A26','A29','A30P','A27','A30']:
  A=len(ALPH[alpha])
  for rule in SHORT:
   for i in range(4):
    k=short.drawkey(A,rng.randrange(969100001,969199999));ref=short.expanded(k,rule);nat=short.engine().expanded(k,rule)
    for f in ['deck','read','S','actions']:assert ref[f]==nat[f],(alpha,rule,i,f)
   checks.append(dict(alphabet=alpha,model=rule,tuple_controls=4,all_fields_equal=True))
 # Every keyword tuple, all five alphabet sizes; direct grouped-face construction.
 tuples=0
 for A in [26,27,29,30]:
  for m in RING:
   for u in range(A):
    for v in range(A):
     order=[u]+([]if u==v else[v])+[a for a in range(A)if a not in(u,v)];base=flatten([list(range(a,83,A))for a in order]);route=list(range(83))if m=='K1'else list(range(0,83,2))+list(range(81,0,-2))if m=='K2'else list(range(0,83,3))+list(range(82,0,-3))+list(range(2,83,3))if m=='R1'else[i**3%83 for i in range(83)]
     assert ring.deck(m,A,u,v)==[base[j]for j in route];assert len(set(ring.increments(m,A,u,v)))==A;tuples+=1
 write(R/'CATALOGUE.json',dict(label='CONTROLS_PASS',short=checks,ring_exhaustive_keyword_tuples=tuples,alphabets=ALPH))

def main():
 clock('stage1_coverage_before');catalogue();books=read(R/'SOURCES.json')['chosen'];rows=[]
 write(R/'COVERAGE_FREEZE.json',dict(before_generation=True,alphabets=['A26','A29','A30P'],models=SHORT+RING,base=BASE,source_seed=969110000,key_seed=969120000,cases_per_cell=8,order='models T1 H2 H3 B3 L1 B2 K1 K2 R1 R2; alphabets A26 A29 A30P',cap=120,coverage='COVERED requires universal written key/plaintext embedding, catalogue audit and eight full legal base searches. NOT_COVERED requires a new-legal/base-zero synthetic witness with separate code verification; otherwise UNDECIDED treated NOT_COVERED.',files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph969_*'))if p.is_file()},packet_content_accessed=False))
 for mi,m in enumerate(SHORT+RING):
  for ai,alpha in enumerate(['A26','A29','A30P']):
   A=len(ALPH[alpha]);basealpha=BASE[alpha];case_rows=[];witness=None
   for i in range(8):
    offset=10000*mi+1000*ai+i;bid=books['Finnish'if alpha=='A29'else'English'][i%6];src=packet(alpha,bid,969110000+offset,conditioned=True);provenance(src);key=short.drawkey(A,969120000+offset)if m in SHORT else ring.drawkey(m,A,969120000+offset);ct=short.encode(m,key,src['plaintext'])if m in SHORT else ring.encode(m,A,key,src['plaintext']);validate_framing(ct);assert all(a!=b for row in ct for a,b in zip(row,row[1:]));physical=short.physical(m,key,src['plaintext'])if m in SHORT else ring.physical(m,A,key,src['plaintext']);assert physical==ct
    # Supplied-key roundtrip proves all nine complete bodies legal under new model.
    if m in SHORT:assert short.engine().evaluate(ct,key,m)==src['plaintext']
    inp=dict(model=m,alphabet=basealpha,ciphertext=ct);saved=G/'outputs'/f'COVER_{m}_{alpha}_{i}.json';out=read(saved)if saved.exists()else(short.solve(inp)if m in SHORT else ring.solve(inp));assert out['status']=='EXHAUSTIVE',('BASE_CAPPED',m,alpha,i)
    name=f'COVER_{m}_{alpha}_{i}';write(G/'inputs'/f'{name}.json',inp);write(G/'outputs'/f'{name}.json',out);write(G/'answers'/f'{name}.json',dict(key=key,source=src,new_alphabet=alpha))
    separate=None
    if not out['hits']and witness is None:
     separate=zero(inp,cap=15)if m in SHORT else ring.compare(inp,out)
     if (separate['label']=='ZERO_CERTIFIED'if m in SHORT else separate['legal']==0):witness=dict(case=i,input_sha256=digest(ct),input_path=str((G/'inputs'/f'{name}.json').relative_to(ROOT)),output_sha256=sha(G/'outputs'/f'{name}.json'),key=key,plaintext_sha256=digest(src['plaintext']),new_full_length_legal=True,base_complete_legal=0,separate=separate)
    case_rows.append(dict(case=i,seed=969110000+offset,book=bid,new_known_key_legal=True,base_full_legal=len(out['hits']),base_tested=out.get('expected_words',out['stats'].get('tested')),capped=False,seconds=out['seconds'],separate=separate))
    clock('coverage_case_checkpoint',cell=f'{m}_{alpha}',case=i,base_legal=len(out['hits']))
   label='NOT_COVERED'if witness else'UNDECIDED';row=dict(cell=f'{m}_{alpha}',model=m,alphabet=alpha,base_alphabet=basealpha,label=label,treat_as_not_covered=True,cases=case_rows,witness=witness,argument='Explicit full-frame ciphertext has zero preimages over every base keyword/affine label key. Therefore no universal containment can hold.'if witness else'No universal embedding proved; no independently certified zero witness in bounded eight plants. Treat as NOT_COVERED, no inherited Eye credit.')
   rows.append(row);write(R/'COVERAGE_CHECKPOINT.json',dict(rows=rows));clock('coverage_cell_checkpoint',cell=row['cell'],label=label)
 write(R/'COVERAGE.json',dict(label='FROZEN',rows=rows,counts=dict(COVERED=sum(r['label']=='COVERED'for r in rows),NOT_COVERED=sum(r['label']=='NOT_COVERED'for r in rows),UNDECIDED=sum(r['label']=='UNDECIDED'for r in rows)),packet_content_accessed=False,base_acceptance='Legality only; no LM, naming fit, crib or score. Base key search includes all six keyword symbols in alphabet,82 multipliers,83 offsets for short rules; all u,v,q for rings.',catalogue_sha256=sha(R/'CATALOGUE.json')))
 clock('stage1_coverage_checkpoint',cells=len(rows))
if __name__=='__main__':stage('coverage',main)
