from source902 import *
from books902 import SETS

def run():
 checkpoint('stage1_calibration_before');start=time.monotonic();rows=[]
 for A in [27,30]:
  scorelp=np.load(G/f'lm{A}.npy');lex=set(read(G/f'lex{A}.json'))
  for bid in SETS[A]['C']:
   local=lm([np.load(G/f'seq{bid}.npy')],A);np.save(G/f'source_lm{bid}.npy',local)
   for i in range(128):
    assert time.monotonic()-start<220,'calibration machine reserve'
    seed=902100000+A*100000+bid*128+i
    pt,attempts=draw(A,f'REAL{A}',local,seed)
    row=dict(A=A,book=bid,index=i,seed=seed,attempts=attempts,plaintext_hash=digest(pt),**score(pt,A,scorelp,lex));rows.append(row)
    with (G/'calibration_packets.jsonl').open('a') as f:f.write(canon(dict(row=row,plaintext=pt))+'\n')
   print('calibration',A,bid,'elapsed',round(time.monotonic()-start,2),flush=True)
 floors={str(A):dict(ngram_floor=min(r['score'] for r in rows if r['A']==A),oov_ceiling=max(r['oov_chars'] for r in rows if r['A']==A),calibration_records=sum(r['A']==A for r in rows),lm_sha256=sha(G/f'lm{A}.npy'),lexicon_sha256=sha(G/f'lex{A}.json')) for A in [27,30]}
 write(R/'CALIBRATION.json',dict(floors=floors,rows=rows,seconds=time.monotonic()-start))
 rule='''# Frozen readability rule — step902

Frozen after calibration C and before generating or measuring H. No threshold may move after H. Both conditions are required on each entire nine-body packet: the sum of conditional natural-log four-gram terms (body positions3 onward; exactly1,000 terms) is at least the floor; and the count of decoded characters inside out-of-lexicon complete tokens is at most the ceiling. Training T supplies both the backoff4gram table and lexicon of all its distinct full whitespace-delimited words, including hapaxes. There is no stemming, corpus-name whitelist, Finnish folding, learned separator, per-window selection, or per-record tuning.

A complete token must be bounded by two observed spaces in the same body. The leading and trailing fragments of every body are ignored. Each nonempty complete token absent from the T lexicon adds its length to the OOV count. This integer never decreases as a body prefix extends; count only after its closing space arrives. Thus OOV>ceiling is a sound prune. The language prefix prune is sound because every remaining log probability is<=0. Selection requires a legal full decode and both thresholds. OOV acceptance measures lexical coverage only, not semantics.

Each floor is the minimum four-gram score and each ceiling the maximum OOV count among384 pre-test REAL-framed C records (128 per each of3 books). The complete packets, not windows, are the calibration unit. This envelope minimizes false rejection on C without tuning to a NONE sample. No H, P or old898 answer selects a threshold. T,C,H,P have disjoint Gutenberg IDs; none is a759 source book. Books and all normalization/model hashes are in BOOKS.json/CALIBRATION.json. Backoff is unchanged898: unigram add0.1, higher-order context mass10, through order4.

The REAL plan builders are byte-identical committed881 SB3L/I_ARC forA27 and FSL/K0P forA30 (via unchanged871 code). Filling preserves881's unchanged75932-sweep Gibbs source, with the LM trained solely on the currently selected C/H/P book. These are book-conditioned generated passages, not verbatim quotations. All pair/fork prefix equalities and inequalities, selected REAL sites, passage edges and no24 clauses are checked. Incidental post-fork24 copies trigger the original deterministic retry scheme. The null uses unchanged759 Gibbs under the T LM and copied898 NONE_0 plan: the same lengths/opening tree/passages, with no late REAL anchors. NONE is a valid B2 plaintext source, and its direct lexical test does not require a key search.

Mandatory H test:512 REAL draws per alphabet, alternating its two H books;512 NONE draws per alphabet on the matched opening framing. Pass iff joint whole-message false rejection<=1% (<=5/512) and NONE acceptance<=1/512. Verbatim H-book windows are an explicitly separate descriptive diagnostic, not substituted for mandatory REAL draws. No threshold change or new candidate follows this test. If neither alphabet passes, stop READABILITY_FAILS before any solver pilot/gate.

Choices with Eye facts exposed: B2 public83-card bank and regional action law, A27/A30 alphabets, six-symbol key, delayed3 interface; nine reset lengths98/102/117/101/136/123/118/119/113; shared opening tree(all nine2, six5, four9, E4/W4/E5 20, E1/W1/E2 24); inherited REAL passage/site/lead-in equality masks and fork/no24 rules; book split, calibration envelope, lexical statistic/boundary convention and planned test sizes. No raw Eye data was opened, read, hashed or fitted.

'''
 for A in [27,30]:
  f=floors[str(A)];rule+=f"A{A}: 4gram floor={f['ngram_floor']:.12f}; OOV character ceiling={f['oov_ceiling']}; calibration n={f['calibration_records']}.\n\n"
 (R/'READABILITY.md').write_text(rule)
 write(R/'READABILITY_FREEZE.json',dict(rule_sha256=sha(R/'READABILITY.md'),calibration_sha256=sha(R/'CALIBRATION.json'),script_sha256=sha(Path(__file__)),source_sha256=sha(R/'source902.py'),common_sha256=sha(R/'common902.py'),heldout_generated=False,floors=floors))
 # Report-only898 historical answers. Kept outside all current calibration or tests.
 diagnosis=read(R/'DIAGNOSIS.json');old=ROOT/'results/small_key_solver_20261102';resc=[]
 for stage,case in [('pilot','pilot_4_PLANT'),('gate','gate_2_PLANT')]:
  p=read(old/'generated'/f'{stage}_answers'/f'{case}.json');pt=p['plaintext'];A=30
  new=score(pt,A,np.load(G/'lm30.npy'),set(read(G/'lex30.json')))
  oldscore=score(pt,A,np.load(old/'generated/lm30.npy'),set())['score']
  fl=floors['30'];resc.append(dict(stage=stage,case=case,old_score=oldscore,old_floor=read(old/'SCORE30.json')['threshold'],old_model_new_floor_margin=oldscore-fl['ngram_floor'],new_model_score=new['score'],new_floor=fl['ngram_floor'],new_model_margin=new['score']-fl['ngram_floor'],new_oov_chars=new['oov_chars'],new_oov_ceiling=fl['oov_ceiling'],both_pass=new['score']>=fl['ngram_floor'] and new['oov_chars']<=fl['oov_ceiling'],warning='old_model_new_floor_margin is dimensionally comparable but not a valid regrade: models changed. New model and floor reported jointly.'))
 diagnosis['new_floor_rescore']=resc;write(R/'DIAGNOSIS.json',diagnosis)
 charge('stage1_C_generate_score_and_freeze',time.monotonic()-start)
 checkpoint('stage1_readability_frozen',seconds=time.monotonic()-start,rule_sha256=sha(R/'READABILITY.md'),floors=floors)
if __name__=='__main__':run()
