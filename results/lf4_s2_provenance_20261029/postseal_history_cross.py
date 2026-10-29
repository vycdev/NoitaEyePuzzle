#!/usr/bin/env python3
"""Read-only post-seal K0 stored-history cross-tab; never rewrites the seal."""
import collections,json
from pipeline import O,G,canon,digest

def main():
    cross=collections.Counter();rows=0
    with (G/'main.jsonl').open() as mainfile,(G/'k0_history_postseal.jsonl').open() as history:
      for line in mainfile:
        w=json.loads(line);assert digest(w['payload'])==w['sha256'];p=w['payload']['source'];x=w['payload']['export']
        for r in x['rows']:
          s=json.loads(next(history));assert digest(s['payload'])==s['sha256'];z=s['payload'];assert (z['trial'],z['i'],z['j'],z['tick'])==(p['trial'],r['i'],r['j'],r['tick'])
          k,l=r['arms']['K0'],r['arms']['LF4'];rows+=1
          if k['eligible'] and l['eligible'] and k['return']!=l['return']:
            direction='loss' if k['return'] else 'gain'
            key=[direction,r['class'],k['relation'],l['relation'],k['raw_equal'],l['raw_equal'],k['effective_equal'],l['effective_equal'],z['depth_0_to_3'],l['history_depth']]
            cross[canon(key)]+=1
      assert not history.readline()
    assert rows==73728
    loss=sum(v for k,v in cross.items() if json.loads(k)[0]=='loss');gain=sum(v for k,v in cross.items() if json.loads(k)[0]=='gain')
    assert (loss,gain)==(4582,2590)
    result={'status':'post-seal supplement; K0 retained history was omitted from original frozen export','rows':rows,'loss':loss,'gain':gain,'key':'direction, provenance, K0 relation, LF4 relation, K0 raw-reader equality, LF4 raw-reader equality, K0 effective-reader equality, LF4 effective-reader equality, corrected K0 history depth, LF4 history depth','counts':dict(sorted(cross.items()))}
    (O/'POSTSEAL_HISTORY_CROSS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'rows':rows,'loss':loss,'gain':gain,'cross_cells':len(cross)}))
if __name__=='__main__':main()
