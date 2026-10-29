"""Informed historical comparison only AFTER NEW_RESULT_SEAL; no old code executed."""
import pathlib,json,hashlib,itertools,datetime
from physical import toy,codec_trace,Deck,Locations,relabel,arrow_counter,kernel_counter
from pipeline import dump
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def main():
 seal=json.loads((HERE/'NEW_RESULT_SEAL.json').read_text())
 for p,v in seal['files'].items():
  b=(HERE/p).read_bytes();assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'],'new result changed'
 paths=['results/class_gated_dose_20261029/'+s for s in ['COVARIANCE.json','encoders.cjs','toy.cjs','theory_check.cjs']];pins={}
 for p in paths:
  b=(ROOT/p).read_bytes();pins[p]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 old=json.loads((ROOT/paths[0]).read_text());cells=next(r for r in old['arms'] if r['id']=='LF4')['cells'];new=json.loads((HERE/'TEMPLATES.json').read_text())['tables'];comparison=[]
 for c in cells:
  N,A=c['N'],c['A'];k=toy(N,A);signature=json.loads(c['exact_signature_alias']);assert signature==[N,A,3,k['actions']]
  n=next(r for r in new if r['N']==N and r['mode']=='LF4' and r['guard']==1 and r['burn']==3)
  assert n['weighted_paths']==c['visited_template_cells'] and n['weighted_visited_conflicts']==c['visited_template_conflicts']
  w=c['witness'];_,sl=codec_trace(k,'LF4',True,w['left_prefix']);_,sr=codec_trace(k,'LF4',True,w['right_prefix']);sr=relabel(sr,w['permutation']);word=[(t*t+t//3+t)%A for t in range(32)];l,_=codec_trace(k,'LF4',True,word,sl);r,_=codec_trace(k,'LF4',True,word,sr);L=[z['face'] for z in l][3:];R=[z['face'] for z in r][3:];assert L==w['L'] and R==w['R']
  comparison.append({'N':N,'A':A,'new_unique_prefix_pairs':n['unique_paths'],'relative_weight':n['relative_face_weight'],'new_and_historical_weighted_paths':n['weighted_paths'],'new_and_historical_weighted_conflicts':n['weighted_visited_conflicts'],'historical_local_cells':c['local_cells'],'historical_local_bank_mismatches':c['local_bank_mismatches'],'historical_witness_exact_physical_replay':True,'actions_match_exactly':True})
 # Literal N6 relative-permutation universe, using only newly written machines.
 k=toy(6,2);word=[(t*t+t//3+t)%2 for t in range(32)];prefixes=list(itertools.product(range(2),repeat=2));states={};lefts={}
 for p in prefixes:
  _,states[p]=codec_trace(k,'LF4',True,list(p));z,_=codec_trace(k,'LF4',True,word,states[p]);lefts[p]=[x['face'] for x in z][3:]
 total=bad=local=localbad=0
 for sigma0 in itertools.permutations(range(6)):
  sigma=list(sigma0);rights={}
  for q in prefixes:
   z,_=codec_trace(k,'LF4',True,word,relabel(states[q],sigma));rights[q]=[x['face'] for x in z][3:]
  for p in prefixes:
   for q in prefixes:
    a=arrow_counter(lefts[p],rights[q]);assert a['first_conflict']==kernel_counter(lefts[p],rights[q]);bad+=not a['censored'];total+=1
  reset=Deck(k,'LF4',True).state()
  for a in range(2):
   _,x=codec_trace(k,'LF4',True,[a],reset);_,y=codec_trace(k,'LF4',True,[a],relabel(reset,sigma));bank=Deck(k,'LF4',True,x).frame()[1];other=Deck(k,'LF4',True,y).frame()[1];assert bank==Locations(k,'LF4',True,x).bank() and other==Locations(k,'LF4',True,y).bank();local+=1;localbad+=[sigma[c] for c in bank]!=other
 assert (bad,total,localbad,local)==(5760,11520,0,1440)
 result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage':'post-new-result-seal informed comparison','historical_pins':pins,'all_four_LF4_template_cells_exact':comparison,'literal_N6_new_machine_check':{'visited_conflicts':bad,'prefix_pair_relative_permutation_cells':total,'relative_permutations':720,'prefix_pairs':16,'local_bank_mismatches':localbad,'local_cells':local,'next_bank_letter_comparisons':local*2,'physical_right_template_paths':720*4,'physical_left_template_paths':4,'denominators':'visited=6!*2^4, local=6!*2, local cell checks entire two-letter NEXT bank after one common input from globally related reset states'},'interpretation':'Zero local mismatches tests COMPLETE-state global relabelling from reset and one input. It does not test history-only synchronization of unrelated reachable prefix starts. The latter can have incompatible previous faces under the raw persistent deck map. All328 LF4 witness ciphertexts and exact action arrays replay independently.','qualification_198':'Group-action and common-right-action sufficient statements remain correct. The finite-reader choose-a-map-after-guard argument needs previous-face/raw-map compatibility for temporary exclusion. The198 note explicitly confines its retained-physical-swap suffix guarantee to a persistent-swap law; that retained-swap statement and its saved TS4 results are not refuted here. An unconditional transfer to LF4 is refuted.','independence':'No historical code executed. Historical implementations read only after complete new tables/report/witness seal; comparison cannot retroactively repair prior claims. Shared key factories limit independence.','verdict':'GUARANTEE_COUNTEREXAMPLE','readable_unknown_text':False}
 dump(HERE/'HISTORICAL_COMPARISON.json',result);print(json.dumps({'literal_N6':[bad,total,localbad,local],'all_four_template_cells':'match'}))
if __name__=='__main__':main()
