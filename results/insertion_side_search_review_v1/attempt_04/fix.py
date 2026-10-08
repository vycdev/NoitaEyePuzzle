from pathlib import Path
p=Path(r'results/insertion_side_search_review_v1/attempt_04/verify.py')
s=p.read_text(encoding='utf-8-sig')
old="assert [list(k) for k in groups]==[v['coefficients'] for v in vertices]"
new="saved={tuple(v['coefficients']):v['events'] for v in vertices}\nassert len(saved)==len(vertices)==len(groups)\nassert set(saved)==set(groups)\nassert all(groups[k]==saved[k] for k in groups)"
s=s.replace(old,new)
s=s.replace("source.write_text(Path(__file__).read_text(encoding='utf-8'),encoding='utf-8')", "source.write_text(Path(__file__).read_text(encoding='utf-8-sig'),encoding='utf-8')")
p.write_text(s,encoding='utf-8')
