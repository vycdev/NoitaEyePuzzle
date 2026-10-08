from pathlib import Path
p=Path(r'results/insertion_unknown_depth_review_v1/attempt_06/verify.py')
s=p.read_text(encoding='utf-8-sig').replace("OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_05'", "OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_06'")
s=s.replace("pivot=c['ciphers'][0][0]; truebits=[int(c['deck'].index(l)<c['k']) for l in labels]", "pivot=c['ciphers'][0][0]; post=c['deck'][:]; first_rank=c['key'][c['bodies'][0][0]]; first_label=post.pop(first_rank); post.insert(c['k'],first_label); assert first_label==pivot; truebits=[int(post.index(l)<c['k']) for l in labels]")
p.write_text(s,encoding='utf-8')
