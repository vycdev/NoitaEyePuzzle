"""Build a truth-free deck witness and verify all postfirst ciphertext events."""
import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];C=ROOT/'results/insertion_fullcoverage_side_v1/CONTROLS.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 controls=json.loads(C.read_text(encoding='utf-8'));rows=[]
 for i in range(6):
  selp=OUT/f'case_{i}_selection_frozen.json';sel=json.loads(selp.read_text(encoding='utf-8')); c=controls[i];pivot=c['ciphers'][0][0]
  post=sel['left_order']+[pivot]+list(reversed(sel['right_outer_to_inner_order']));hist=[0]*83;count=0
  for cipher in c['ciphers']:
   deck=post[:]
   for t,target in enumerate(cipher):
    r=deck.index(target)
    if t>0:hist[r]+=1;count+=1
    card=deck.pop(r);deck.insert(41,card);assert card==target
  assert hist==sel['rank_histogram']
  rows.append({'case_index':i,'postfirst_deck':post,'postfirst_event_count':count,'literal_replay_matches':True,'replayed_rank_histogram':hist,'optimizer_rank_histogram_matches_literal':True,'selection_sha256':sha(selp)})
 out={'status':'TRUTH_FREE_POSTSELECTION_WITNESSES','source_controls_sha256':sha(C),'cases':rows,'disclosure':'This audit read ciphers and frozen selections only. It did not read truth deck, rank key, or plaintext.'}
 with (OUT/'POSTSELECTION_WITNESSES.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(out,f,indent=2);f.write('\n')
 print(json.dumps([{'case_index':x['case_index'],'events':x['postfirst_event_count'],'replay':x['literal_replay_matches']} for x in rows]))
if __name__=='__main__':main()
