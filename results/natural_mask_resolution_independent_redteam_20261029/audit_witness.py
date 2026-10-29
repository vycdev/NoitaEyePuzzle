"""Cross-check that every positive pair and fixed pair has a physical audit."""
import json,sys
pairs={}
for line in open(sys.argv[1]):
 r=json.loads(line);pairs[(r['trial'],r['cell'],r['arm'],r['i'],r['j'])]=r
ids=set(json.load(open(sys.argv[3]))[:2]);count=0; positives=0; fixed=0
for line in open(sys.argv[2]):
 p=json.loads(line);assert p['characters']==1027
 for w in p['witnesses']:
  key=(p['trial'],p['cell'],p['id'],w['i'],w['j']);r=pairs[key];assert w['mask']==r['mask']
  expected=[(z[0],z[0]+z[1]) for z in r['runs'] if z[1]>=13];got=[(z['start'],z['end']) for z in w['runs'] if z['kind']=='run'];assert got==expected
  assert sum(z['kind']=='mask' for z in w['runs'])==int(r['mask']);assert all(z['output_all'] for z in w['runs'] if z['kind']=='run')
  positives+=bool(r['mask'] or r['any13']);fixed+=w['fixed'];count+=1
  del pairs[key]
for key,r in pairs.items():
 assert not r['mask'] and not r['any13'],f'missing positive audit {key}'
 if key[0] in ids and key[3:]==(0,1):raise AssertionError('missing fixed-pair audit')
print(json.dumps({'positive_pairs_audited':positives,'fixed_pairs_audited':fixed,'witness_records':count,'unmatched_positive':0}))
