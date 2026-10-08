from pathlib import Path
p=Path(r'results/insertion_side_search_review_v1/attempt_06/verify.py')
s=p.read_text(encoding='utf-8-sig').replace("OUT=ROOT/'results/insertion_side_search_review_v1/attempt_02'", "OUT=ROOT/'results/insertion_side_search_review_v1/attempt_06'")
p.write_text(s,encoding='utf-8')
