"""Independent prefix DP, reverse no-reuse test and conditional N24 calibration."""
from collections import Counter
import json
import subprocess
import time
from test import OUT,B,ABC,verse,shuffled,scatter
from bounds import ALLOWED
from windows import training
from replay import inputs

def main():
    start = time.perf_counter()
    grams = training()
    lines = [str(len(grams))]
    lines.extend(' '.join(str(ABC.index(c)) for c in g) for g in sorted(grams))
    lines.append(' '.join(str(ABC.index(c.upper()) if c.isalpha() else
                        29 if c in ALLOWED[54] else 30) for c in ABC))
    lines.append(' '.join(str(ABC.index(c)) for c in B))
    rows,marker = inputs()
    plants = [scatter(verse(lang)[:100],step,B) for lang in ['EN','FI'] for step in (20,-20)]
    def run(cases):
        s = lines+[' '.join(map(str,row)) for row in cases]
        output = subprocess.check_output(['generated/work_W529/reverse'],input='\n'.join(s)+'\n',text=True)
        ans = [list(map(int,x.split())) for x in output.splitlines()]
        assert len(ans)==len(cases)
        for possible,calls,*hist in ans:
            assert len(hist)==39 and sum(hist)==880 and 0<=possible<=sum(hist[31:])
        return ans
    *controls,eye = run(plants+[rows[3]])
    assert all(x[0]>0 and x[-1]>0 for x in controls)
    ref = json.loads((OUT/'five.json').read_text())
    assert {str(i):n for i,n in enumerate(eye[2:]) if n}==ref['hist']
    assert eye[0]==ref['possible']
    print(eye,flush=True)
    scores = []
    calls = 0
    for start_i in range(0,999,25):
        cases = [shuffled(rows,marker,i,23,'restart')[3] for i in range(start_i,min(start_i+25,999))]
        batch = run(cases)
        scores += [x[0] for x in batch]
        calls += sum(x[1] for x in batch)
        if len(scores)%100==0:
            print(len(scores),time.perf_counter()-start,flush=True)
    assert len(scores)==999
    hits = sum(x>=eye[0] for x in scores)
    out = dict(controls=controls,eye=eye,calls=calls,hist=dict(sorted(Counter(scores).items())),
               hits=hits,p=(1+hits)/1000,any=sum(x>0 for x in scores),seconds=time.perf_counter()-start)
    print(hits,out['p'],out['any'],min(scores),sorted(scores)[499],max(scores),out['seconds'])
    (OUT/'reverse.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    main()
