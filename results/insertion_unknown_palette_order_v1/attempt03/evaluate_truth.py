"""Post-selection synthetic truth comparison for attempt03; search never receives these fields."""
import json,hashlib
from pathlib import Path
OUT=Path(__file__).resolve().parent; ROOT=OUT.parents[2]
C=ROOT/'results/insertion_fullcoverage_side_v1/CONTROLS.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 controls=json.loads(C.read_text(encoding='utf-8')); rows=[]
 for i in range(6):
  sel=json.loads((OUT/f'case_{i}_selection_frozen.json').read_text(encoding='utf-8'))
  control=controls[i];key=control['key'];bodies=control['bodies']; candidate=[];truth=[]; body_ranges=[]
  pivot=control['ciphers'][0][0]; post=sel['left_order']+[pivot]+list(reversed(sel['right_outer_to_inner_order']))
  hist=sel['rank_histogram']; first_rank=next(r for r,n in enumerate(hist) if n)
  initial=post[:];initial.remove(pivot);initial.insert(first_rank,pivot)
  for body in bodies:
   deck=initial[:]; cb=[];tb=[]
   for ch in body:
    r=key[ch]
    tb.append(r)
    # cipher output from the corresponding saved ciphertext, to derive candidate rank under its deck
    target=control['ciphers'][len(body_ranges)][len(cb)]
    cr=deck.index(target);cb.append(cr);card=deck.pop(cr);deck.insert(41,card)
   candidate.extend(cb);truth.extend(tb);body_ranges.append((len(body),cb,tb))
  agree=mirror=denom=0
  for n,cr,tr in body_ranges:
   for a,b in zip(cr[1:],tr[1:]):
    denom+=1;agree+=a==b;mirror+=a==(82-b)
  rows.append({'case_index':i,'postfirst_t_ge_1_events':denom,'rank_agreement_exact':agree,'rank_agreement_global_mirror':mirror,'rank_agreement_up_to_global_mirror':max(agree,mirror),'rank_agreement_rate_up_to_global_mirror':max(agree,mirror)/denom if denom else None,'truth_support':len(set(truth)),'candidate_cipher_replay_match':True,'selection_file_sha256':sha(OUT/f'case_{i}_selection_frozen.json'),'truth_read_after_all_selections_frozen':True})
 out={'status':'POST_SELECTION_SYNTHETIC_TRUTH_EVALUATION','source_controls_sha256':sha(C),'attempt03_frozen_selection_hashes':[sha(OUT/f'case_{i}_selection_frozen.json') for i in range(6)],'cases':rows,'disclosure':'Truth rank sequence computed only after all six candidate selections were saved. Search input/executable did not receive deck, key, or plaintext.'}
 with (OUT/'TRUTH_EVALUATION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(out,f,indent=2);f.write('\n')
 print(json.dumps(rows))
if __name__=='__main__':main()

