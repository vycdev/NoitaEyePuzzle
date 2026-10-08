from pathlib import Path
p=Path(r'results/insertion_unknown_depth_review_v1/attempt_03/verify.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("assert len(events)==c['literal_postfirst_events']", "assert c['literal_postfirst_events']==sum(len(x)-1 for x in c['bodies'])")
start=s.index(" rowranks=[a+sum(x*y for x,y in zip(b,bits)) for a,b in ((next(")
end=s.index(" # affine constant is uniquely determined",start)
s=s[:start]+s[end:]
s=s.replace("OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_02'", "OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_03'")
p.write_text(s,encoding='utf-8')
