#!/usr/bin/env python3
"""Post-seal diagnostic: K0's unused stored 12-symbol sparse-chart history."""
import collections,hashlib,json
from pathlib import Path
from pipeline import O,G,canon,digest,physical

def h12(seq,t,sentinel):return ([sentinel]*12+seq[:t])[-12:]
def depth(a,b):
    d=0
    for x,y in zip(reversed(a),reversed(b)):
        if x!=y:break
        d+=1
    return min(d,3)

def main():
    target=G/'k0_history_postseal.jsonl';counts=collections.Counter();groups=0
    with (G/'main.jsonl').open() as src,target.open('x') as out:
      for line in src:
        w=json.loads(line);assert digest(w['payload'])==w['sha256'];p=w['payload']['source'];x=w['payload']['export'];key=p['key']
        assert key['K']==0 and key['H']==12
        st=[physical(key,s,'K0',True)[1] for s in p['pt']];sentinel=len(key['read'])
        for row in x['rows']:
          i,j,t=row['i'],row['j'],row['tick'];u,v=st[i][t],st[j][t];a,b=h12(p['pt'][i],t,sentinel),h12(p['pt'][j],t,sentinel)
          z=row['arms']['K0'];same_deck=u['deck']==v['deck'];hist_equal=a==b;prev_equal=u['prev']==v['prev'];ret=z['return']
          strict=bool(ret and same_deck and hist_equal and prev_equal);historical=bool(ret and same_deck and hist_equal)
          relation='R2' if strict else 'R3' if ret and u['effective']==v['effective'] else 'different_reader' if ret else 'absent'
          counts['rows']+=1;counts['strict_R2']+=strict;counts['historical_R2']+=historical;counts['relation_changes']+=relation!=z['relation'];counts['historical_changes']+=historical!=z['historical_R2'];counts['depth_'+str(depth(a,b))]+=1
          record={'trial':p['trial'],'i':i,'j':j,'tick':t,'stored_history':[a,b],'depth_0_to_3':depth(a,b),'strict_R2':strict,'historical_R2':historical}
          out.write(canon({'payload':record,'sha256':digest(record)})+'\n')
        groups+=1
    assert groups==64 and counts['rows']==73728
    assert counts['relation_changes']==0 and counts['historical_changes']==0
    # Every supplementary row is hash-checked and keyed to its sealed opportunity.
    seen=set()
    with target.open() as f:
      for line in f:
        w=json.loads(line);assert digest(w['payload'])==w['sha256'];r=w['payload'];key=(r['trial'],r['i'],r['j'],r['tick']);assert key not in seen;seen.add(key)
    assert len(seen)==counts['rows']
    h=hashlib.sha256(target.read_bytes()).hexdigest()
    receipt={'status':'supplementary post-seal audit, not a retroactive code freeze','groups':groups,'counts':dict(counts),'path':str(target),'bytes':target.stat().st_size,'sha256':h,'limitation':'original sealed exporter stored K0 reader history as empty; it omitted the inactive 12-symbol chart history retained by the completed sparse-chart engine. The R2 counts and all S2/provenance signed totals are unchanged. K0 history-depth breakdown requires this post-seal supplement.'}
    (O/'POSTSEAL_K0_HISTORY_AUDIT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if __name__=='__main__':main()
