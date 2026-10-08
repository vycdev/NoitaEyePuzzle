from pathlib import Path
p=Path(r'results/insertion_unknown_depth_review_v1/attempt_05/verify.py')
s=p.read_text(encoding='utf-8-sig').replace("OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_04'", "OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_05'")
s=s.replace(" true=[c['key'][ch] for ch,a,b,t in events]\n", " true=[c['key'][ch] for ch,a,b,t in events]\n sr=result['cases'][i]\n")
p.write_text(s,encoding='utf-8')
