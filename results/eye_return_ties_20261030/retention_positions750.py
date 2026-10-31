from retention750 import *
clock('retention_positions_descriptive_before');save('RETENTION_POSITIONS_EXPECTED.json',dict(status='EXPECTED_FIRST',fixture=dict(true=4,fringe_positions=2,accidental_positions=2,total=8)))
rows=[]
for p in stream(OLD/'generated/screen/packets.jsonl'):
 if p['s'] or p['placement']!='PROPORTIONAL':continue
 es,fr,ct=classify(p['H']);u=graph(ES);d=graph(es);planted=[g for g in u.groups() if len(g)>1];true=set()
 for g in planted:
  cc=collections.Counter(d.root(x) for x in g)
  true.update(x for x in g if cc[d.root(x)]>=2)
 detected={x for e in es for x in e};fpos={x for e in fr for x in e}-true;apos=detected-true-fpos
 rows.append(dict(trial=p['trial'],machine=p['machine'],language=p['language'],book=p['book']['book'],true_positions=len(true),fringe_positions=len(fpos),accidental_positions=len(apos),true_edges=ct.get('true',0),fringe_edges=ct.get('fringe',0),accidental_edges=ct.get('accidental',0)))
out={}
for m in MACHINES:
 v=sorted([r for r in rows if r['machine']==m],key=lambda r:r['trial']);tags=[(r['language'],r['book']) for r in v];out[m]={k:boot([r[k] for r in v],tags) for k in ('true_positions','fringe_positions','accidental_positions','true_edges','fringe_edges','accidental_edges')}
save('RETENTION_POSITIONS.json',dict(status='LATE_DESCRIPTIVE',n=64,groups=out,definition='Detected positions partitioned true first (own planted partner in component), then extension fringe, then remaining accidental. Edge types from original retained alignment audit. Does not affect strict-retention label.'))
with (G/'retention_position_rows.jsonl').open('w') as f:
 for r in rows:f.write(json.dumps(r)+'\n')
clock('retention_positions_descriptive_checkpoint')
