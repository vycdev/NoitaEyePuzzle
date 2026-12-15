"""Follow-up 7. Frequencies of agreement between two all-offset searches."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import os
import json
import subprocess
import time
from base import CELLS,OUT,TMP,model,alignment,save,physical,CUTS
from detector import detect,summary
from replay import other
from unrestricted import compile_scan,all_tests,truth
from short import make,variant

ARMS=('short','longB','longC','edited','three')
# Original job used a UTC cutoff. A later replay must not inherit that date.
LIMIT=os.environ.get('W799_DEADLINE')
SECTION='agreement'


def utc():
    return subprocess.check_output(['date','-u','+%Y%m%d%H%M%S'],text=True).strip()


def batch(arg):
    cell,first=arg
    lang,act=cell
    label=lang+str(act)
    target=tuple(json.loads((OUT/'main.json').read_text())['observed']['score'])
    stats={arm:Counter() for arm in ARMS}
    for i in range(first,first+10):
        if LIMIT and utc()>=LIMIT:
            break
        tx,org,p,t,key=make(lang,act,i,SECTION)
        loc=tuple(org.items())
        goal=alignment(org)
        check=i<2
        for arm in ARMS:
            text=variant(tx,org,p,t,'edited' if arm=='three' else arm,lang,act,i,SECTION)
            if arm=='three':
                text[p]=tx[p][:]
            ct=model.encode(text,key)
            h,g,j=detect(ct)
            s=summary(j,goal)
            strong=all_tests(ct,check)[1]
            if arm in ('edited','three'):
                truth(ct,loc,CUTS)
                assert strong[loc][3]
            if check:
                assert ct==physical(text,key)
                alt=other(ct)
                assert all(alt[k]==s[k] for k in ('winner','score','ties','alignments','joins'))
            left={k[:5] for k in j}
            right={alignment(dict(k)) for k in strong}
            easier={alignment(dict(k)) for k,row in strong.items() if any(row[:3])}
            same=bool(left) and left==right
            four=same and len(left)>=4
            three_needed=four and not easier
            v=stats[arm]
            v.update(dict(n=1,triangle=bool(left),swap=bool(right),both=bool(left & right),same=same,
                          four=four,all_three=three_needed,ge_and_all_three=three_needed and s['score']>=target,
                          first_pass=s['winner'] in right,winner_true=s['selected'],true_pass=goal in right,
                          true_easier=goal in easier,min_three=bool(right) and not easier))
    return label,stats


if __name__=='__main__':
    begin=time.monotonic()
    compile_scan()
    out={l+str(a):{v:Counter() for v in ARMS} for l,a in CELLS}
    tasks=[(cell,i) for i in range(0,300,10) for cell in CELLS]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for i,(label,stats) in enumerate(pool.map(batch,tasks),1):
            for arm,c in stats.items():
                out[label][arm].update(c)
            if i%4==0:
                (TMP/'agreement_progress.json').write_text(json.dumps(out))
                print(utc(),i,len(tasks),round(time.monotonic()-begin,3),flush=True)
    save('agreement',dict(cells=out,seconds=round(time.monotonic()-begin,3),
                         full=all(w['n']==300 for c in out.values() for w in c.values())))
