"""Confirm the recorded rank-pair obstructions without using the decision solvers."""
from collections import Counter
import json
import time
from replay import OUT, consistent, physical, observations


def verify():
    before=time.process_time()
    panels=physical()
    results={}
    for filename in ['cells','late_cells']:
        cases=json.loads((OUT/(filename+'.json')).read_text())
        stats=Counter()
        for key,row in cases.items():
            if not key.startswith('balanced/'):
                continue
            _,stop,reader,mix,stride,j,direction=key.split('/')
            start=3 if reader=='c3' or reader.startswith('F2') else 1
            cut=25-start if filename.startswith('late') else 0
            ids=[9*t+p for t in range(int(j)+1+cut, max(map(len,panels))-start)
                 for p,panel in enumerate(panels) if t+start<len(panel)]
            if row['status']=='no':
                assert row['how']=='cycle'
                ids=ids[:ids.index(row['first'])+1]
                obs=observations(key,ids,panels,raw=True)
                assert not consistent(obs)
                assert consistent(obs[:-1])
                stats['first_conflict_confirmed']+=1
            else:
                assert row['status']=='yes'
                assert consistent(observations(key,ids,panels,raw=True))
                stats['no_cycle_conflict']+=1
        assert sum(stats.values())==432
        results[filename]=stats
    results['cpu']=time.process_time()-before
    return results


if __name__=='__main__':
    data=verify()
    print(data)
    (OUT/'rank_replay.json').write_text(json.dumps(data,indent=1)+'\n')
