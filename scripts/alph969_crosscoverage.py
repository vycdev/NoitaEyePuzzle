"""Additional A30P short-rule containment in already empty A30 legality grids."""
from alph969_common import *
from alph969_gate_source import packet,provenance
import alph969_shortmodel as short
import ast

def main():
 clock('stage1_additional_A30_identity_before');rows=[];source=ROOT/'scripts/a30_speed942_reference.py';tree=ast.parse(source.read_text());env=dict(math=math,itertools=itertools)
 # Extract pure model functions only; never execute historical path/common/runner code.
 chosen=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.Assign))and(isinstance(n,ast.FunctionDef)and n.name in('rotate','permutation','expand')or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='_original_permutation'for t in n.targets))]
 for n in chosen:exec(compile(ast.Module(body=[n],type_ignores=[]),str(source),'exec'),env)
 receipt_paths={m:'results/a30_queue_954_20261103/EYE_'+m+'.json'for m in SHORT if m!='L1'};receipt_paths['L1']='results/joint_labelprop_20261102/STAGE_G/L1_EYE_RESULT.json'
 fr=dict(before_fresh_generation=True,seed=969730000,key_seed=969740000,cases_per_cell=8,cells=[m+'_A30P'for m in SHORT],base='A30',initial_designated_comparator='A27',why_late='The task explicitly designated A27 for A30P. Those30 original comparison decisions are correct relative to that comparator. Additional A30 empty runs already settle the six30-symbol short-rule cells; this is a universal numeric alphabet-renaming identity, independent of new gate outcomes. Discovered during Stage2 before any Eye access; all redundant synthetic phases retained uncredited as new attempts.',model_source=str(source.relative_to(ROOT)),model_sha256=sha(source),receipts={m:dict(path=p,sha256=sha(ROOT/p))for m,p in receipt_paths.items()},files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph969_*'))if p.is_file()});write(R/'CROSS_A30_FREEZE.json',fr)
 books=read(R/'SOURCES.json')['chosen']['English']
 for j,m in enumerate(SHORT):
  hist=read(ROOT/receipt_paths[m]);hist=hist.get('result',hist);assert hist['label']=='EYE_EMPTY'and hist['accepted_keys']==0 and hist['complete']and hist['source_sha256']=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';cases=[];catalogue=[]
  for i in range(4):
   key=short.drawkey(30,969750000+100*j+i);p=dict(A=30,law=m,word=key['w'],label_multiplier=key['mul'],label_offset=key['off'],counter=0,table=[]);base=env['expand'](p);new=short.expanded(key,m)
   for f in ['deck','read','S','actions']:assert base[f]==new[f]
   catalogue.append(dict(tuple=i,all_fields_identical=True,key=key))
  for i in range(8):
   src=packet('A30P',books[i%6],969730000+100*j+i);provenance(src);key=short.drawkey(30,969740000+100*j+i);ct=short.encode(m,key,src['plaintext']);assert short.physical(m,key,src['plaintext'])==ct;inp=dict(model=m,alphabet='A30',ciphertext=ct);out=short.solve(inp,cap=120);assert out['status']=='EXHAUSTIVE'and any(h['key']==key and h['plaintext']==src['plaintext']for h in out['hits']);assert all(list(map(len,h['plaintext']))==L for h in out['hits']);name=f'CROSS_A30_{m}_{i}';write(G/'inputs'/f'{name}.json',inp);write(G/'outputs'/f'{name}.json',out);write(G/'answers'/f'{name}.json',dict(key=key,source=src));cases.append(dict(case=i,book=src['book'],base_full_legal=len(out['hits']),known_key_retained=True,body_lengths=L,output_sha256=sha(G/'outputs'/f'{name}.json'),seconds=out['seconds']))
  rows.append(dict(cell=m+'_A30P',model=m,alphabet='A30P',label='COVERED',covering_base='A30',historical_receipt=fr['receipts'][m],catalogue=catalogue,cases=cases,proof='Map each A30P letter to the A30 letter with the same numeric index. Every keyword digit, multiplier and offset is unchanged. Both size30 models have identical read=floor(83*a/30), support sets, columnar deck route, per-letter actions, delayed3 mixing/reset and finite paid key domain30^6*82*83. The frozen base solver accepts every fully legal plaintext, without a language filter. Thus every new key/plaintext gives the identical ciphertext under an enumerated accepted base key; the old exhaustive empty Eye census covers the entire cell, irrespective of source readability.'))
  write(R/'CROSS_A30_CHECKPOINT.json',dict(rows=rows));clock('cross_A30_cell_checkpoint',cell=m+'_A30P')
 write(R/'COVERAGE_SUPPLEMENT.json',dict(label='FROZEN_ADDITIONAL_COVERAGE',rows=rows,original_coverage_sha256=sha(R/'COVERAGE.json'),effective_counts=dict(COVERED=6,NOT_COVERED=24,UNDECIDED=0),Eye_access=False,no_new_Eye_authorization_for_covered=True,stage_order_disclosure=fr['why_late']));clock('stage1_additional_A30_identity_checkpoint')
if __name__=='__main__':stage('cross_A30_coverage',main)
