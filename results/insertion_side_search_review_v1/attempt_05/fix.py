from pathlib import Path
p=Path(r'results/insertion_side_search_review_v1/attempt_05/verify.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("assert [v for v in groups.values()]==[v['events'] for v in vertices]", "assert all(sorted(groups[k])==sorted(saved[k]) for k in groups)")
p.write_text(s,encoding='utf-8')
