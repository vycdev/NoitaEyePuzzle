"""Conservative final citation/novelty audit; never changes sealed experiments."""
import datetime as dt,json,re
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[1]
cat=json.loads((D/'CATALOG.json').read_text());lines=(R/'notes/IDEAS.md').read_text().splitlines();m=json.loads((R/'data/research-map.json').read_text())
terms={'SUM83':'SMF-pure_rotation','AFF83':'hidden nonzero multiplier','HASH8':'IM9-CH8','TAB83':'IM6-M17','LCG82':'game-style RNG','DIO83':'IM24-RF10','FLETCH':'IM6-M12','ADLER':'mod-101','NIBBLE':'IM11-LD20','GRAY':'A19','WORDRESET':'IM11-SPACE','DIGITS5':'Two-character affine','ROTORCOUNT':'IM9-RB','LAGXOR':'finite_memory','MIX32':'IM27-HSH','PAPERPAIR':'IM6-M13','HISTSEED':'game-style RNG','COUNTERONLY':'autonomous'}
fallback={'HASH8':'IM11-CR','NIBBLE':'nilpotent','WORDRESET':'full reset','DIGITS5':'affine','ROTORCOUNT':'ring accumulators','ADLER':'mod101'}
downgrades={'FLETCH':'Two additive checksum registers are a close shear-register extension of IM6-M12, even though the precise Fletcher order differs.','ROTORCOUNT':'Per-letter tally is conservatively treated as an extension of existing ring accumulators.','PAPERPAIR':'Two small wheels are conservatively a pin-wheel/odometer extension (IM6-M13/U2).'}
scores=[(5,5),(5,4),(4,4),(4,4),(5,3),(4,3),(5,2),(5,2),(4,2),(4,2),(4,2),(0,0),(3,2),(5,1),(5,1),(4,1),(0,0),(0,0)]
rows=[]
for x,(cheap,plaus) in zip(cat['ideas'],scores):
    term=terms[x['id']];hits=[dict(path='notes/IDEAS.md',line=i+1,excerpt=s) for i,s in enumerate(lines) if term.lower() in s.lower()]
    if not hits:
        term=fallback.get(x['id'],term);hits=[dict(path='notes/IDEAS.md',line=i+1,excerpt=s) for i,s in enumerate(lines) if term.lower() in s.lower()]
    nodes=[dict(id=n['id'],title=n.get('title'),rule=n.get('rule')) for n in m['nodes'] if any(t in n.get('id','') for t in ('autonomous-recurrence','third-order-feedback','affine-coordinate','idea-marathon-five-passage-groupoid'))]
    rows.append(dict(id=x['id'],new_scoped=x['new_scoped'] and x['id'] not in downgrades,nearest=x['nearest'],citations=hits[:3],relevant_map_nodes=nodes,cheapness=cheap,plausibility=plaus,product=cheap*plaus,original_rank=x['rank'],build=x['build'],downgrade=downgrades.get(x['id'])))
z=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),ideas=18,initial_new=12,final_new=sum(x['new_scoped'] for x in rows),rows=rows,scope='Local concrete-generator novelty, not worldwide novelty or a new mathematical family. Conservative final audit downgrades three unbuilt ideas; no tested law or selection changed. Cost/plausibility scores are an explicit presentation of the already frozen rank order, added at closeout rather than claimed as precomputed probabilities.',additional_exact_context=['results/idea_marathon_6_20261029/CATALOG.json','notes/IDEA_MARATHON_6_20261029.md','scripts/fingerprint_catalogue_20261029.cjs'])
assert z['final_new']>=z['ideas']/2
(D/'NOVELTY_ADDENDUM.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n');print(json.dumps({k:z[k] for k in ('ideas','initial_new','final_new')}))
