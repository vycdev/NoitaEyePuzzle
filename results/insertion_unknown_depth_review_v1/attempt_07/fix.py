from pathlib import Path
p=Path(r'results/insertion_unknown_depth_review_v1/attempt_07/verify.py')
s=p.read_text(encoding='utf-8-sig').replace("OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_06'", "OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_07'")
s=s.replace("assert source_exec['pins']==source_start['source_pins']", "assert source_exec['pins']==source_start['source_pins']\nassert source_exec['binary_sha256']==pins['search.exe']")
s=s.replace("sel=selections[i]; assert sel['index']==i and sel['seed']==c['seed']", "sel=selections[i]; assert sel['index']==i and sel['seed']==c['seed']\n assert sel['input_sha256']==sha(SRC/f'case_{i:02d}.txt') and sel['output_sha256']==sha(SRC/f'case_{i:02d}_search.json')")
p.write_text(s,encoding='utf-8')
