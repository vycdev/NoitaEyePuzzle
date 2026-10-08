from pathlib import Path
p=Path(r'results/insertion_unknown_depth_review_v1/attempt_04/verify.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_03'", "OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_04'")
needle=" true=[c['key'][ch] for ch,a,b,t in events]\n"
insert=" true=[c['key'][ch] for ch,a,b,t in events]\n pivot=c['ciphers'][0][0]; truebits=[int(c['deck'].index(l)<c['k']) for l in labels]\n side_match=sum(x==y for x,y in zip(bits,truebits)); side_match_mirror=max(side_match,82-side_match)\n observed=len(set(z for cb in c['ciphers'] for z in cb))\n assert side_match_mirror==sr['side_bits_correct_up_to_mirror']\n assert (side_match_mirror==82)==sr['exact_side_recovery_up_to_mirror']\n assert observed==c['observed_cipher_label_coverage']==sr['observed_label_coverage']\n assert (observed==83)==c['full_83_coverage']==sr['full_83_label_coverage']\n assert min(c['k'],82-c['k'])==sr['true_k_up_to_mirror']\n"
s=s.replace(needle,insert)
s=s.replace("'rank_events_exact_to_planted':exact,", "'side_bits_correct_up_to_mirror':side_match_mirror,'exact_side_recovery_up_to_mirror':side_match_mirror==82,'observed_label_coverage':observed,'full_83_label_coverage':observed==83,'rank_events_exact_to_planted':exact,")
p.write_text(s,encoding='utf-8')
