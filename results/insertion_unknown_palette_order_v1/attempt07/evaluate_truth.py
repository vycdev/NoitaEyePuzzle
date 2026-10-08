"""Read synthetic truth only after all attempt07 search selections are frozen and witnessed."""
import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];C=ROOT/'results/insertion_fullcoverage_side_v1/CONTROLS.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 controls=json.loads(C.read_text(encoding='utf-8'));wit=json.loads((OUT/'POSTSELECTION_WITNESSES.json').read_text(encoding='utf-8'));rows=[]
 assert wit['status']=='TRUTH_FREE_POSTSELECTION_WITNESSES'
 for i in range(6):
  c=controls[i];key=c['key'];post=wit['cases'][i]['postfirst_deck'];candidate=[];truth=[];exact=mirror=denom=0;truthranks=[]
  for body,cipher in zip(c['bodies'],c['ciphers']):
   deck=post[:];cr=[];tr=[]
   for ch,target in zip(body,cipher):
    cr.append(deck.index(target));tr.append(key[ch]);card=deck.pop(cr[-1]);deck.insert(41,card)
   for a,b in zip(cr[1:],tr[1:]):denom+=1;exact+=a==b;mirror+=a==(82-b)
   candidate.extend(cr);truth.extend(tr);truthranks.extend(tr[1:])
  rows.append({'case_index':i,'m':c['m'],'postfirst_events_t_ge_1':denom,'rank_agreement_exact':exact,'rank_agreement_mirror':mirror,'rank_agreement_up_to_global_mirror':max(exact,mirror),'rank_agreement_rate_up_to_global_mirror':max(exact,mirror)/denom,'truth_support_t_ge_1':len(set(truthranks)),'postfirst_literal_replay_confirmed_before_truth_read':True})
 out={'status':'POST_SELECTION_SYNTHETIC_TRUTH_COMPARISON','source_controls_sha256':sha(C),'witnesses_sha256':sha(OUT/'POSTSELECTION_WITNESSES.json'),'selection_hashes':[sha(OUT/f'case_{i}_selection_frozen.json') for i in range(6)],'cases':rows,'disclosure':'All optimizer selections were frozen and all postfirst witnesses replay-verified before reading truth deck/key/plaintext. These are reused positive controls; no blinded evaluation.'}
 with (OUT/'TRUTH_EVALUATION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(out,f,indent=2);f.write('\n')
 print(json.dumps(rows))
if __name__=='__main__':main()
