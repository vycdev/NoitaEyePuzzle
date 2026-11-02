from runtime904 import *
def run():
 checkpoint('stage3_controls_before');t=time.monotonic();fast=Native();base=Native(False);rows=[];checker=load('physical904',R/'checker898_reused904.py');passed=read(R/'HELDOUT.json')['passing_alphabets']
 for i in range(64):
  A=passed[i%len(passed)];bid=SETS[A]['P'][(i//len(passed))%2];seed=904300000+i;p=natural(A,bid,seed);pt=p['plaintext'];k=ENC.key(random.Random(seed+1000),A);cipher=ENC.encode(pt,**k)
  baseline=base.evaluate(cipher,k,bound=-1e290);chosen=fast.evaluate(cipher,k);ft=features(pt,A);rule=read(R/'CALIBRATION.json')['rules'][str(A)]
  assert baseline['legal'] and baseline['plaintext']==pt and abs(baseline['score']-ft['score'])<1e-7
  assert chosen['legal']==accepts(ft,rule),'UNSOUND_WORD_OR_NGRAM_PRUNE'
  assert not chosen['legal'] or chosen['plaintext']==pt
  assert checker.physical(pt,k)==cipher and checker.physical(cipher,k,True)==pt
  # Test final rejection by full metric, and exact legality for a neighboring
  # key. A pruned decode can never be selected by the full frozen rule.
  wrong=dict(k,w=k['w'][:]);wrong['w'][i%6]=(wrong['w'][i%6]+1)%A
  fullwrong=base.evaluate(cipher,wrong,bound=-1e290);prunedwrong=fast.evaluate(cipher,wrong)
  expectedwrong=fullwrong['legal'] and accepts(features(fullwrong['plaintext'],A),rule)
  assert prunedwrong['legal']==expectedwrong
  rows.append(dict(index=i,A=A,book=bid,seed=seed,true_key=k,ciphertext_hash=digest(cipher),truth_passes_frozen_rule=accepts(ft,rule),retained=chosen['legal'],ngram_margin=ft['score']-rule['ngram_floor'],word_margin=rule['word_ceiling']-metric(ft,rule['candidate']),baseline_matches=True,independent_physical_matches=True,neighbor_prune_matches=True))
 write(R/'PRUNE_CONTROLS.json',dict(n=64,retained=sum(r['retained'] for r in rows),all_prunes_sound=True,rows=rows,proof='Unigram costs and OOV increments are nonnegative, so charging a closed word can only increase cost. Future ngram terms are nonpositive. Every rejected prefix therefore fails the corresponding whole-message rule; ignore unclosed edge fragments. Exact physical decoding and baseline898 agree on every control. Retention is also measured unconditionally on the64 fresh packets.',seconds=time.monotonic()-t))
 charge('stage3_prune_controls',time.monotonic()-t);checkpoint('stage3_controls_complete',retained=sum(r['retained'] for r in rows),n=64)
if __name__=='__main__':run()
