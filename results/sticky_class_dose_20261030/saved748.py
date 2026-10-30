from common748 import *
def run():
 start=clock('stage0_before');table={};pins=[]
 for c,folder in [('661','repeat_map_delay_tension_20261030'),('644','r63_held_out_card_20261030')]:
  path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results')/folder/'generated/main/rows.jsonl';by=collections.defaultdict(list)
  for r in stream(path):by[r['id']].append(r)
  pins.append(pin(path));table[c]={}
  for a in sorted(by,key=lambda x:(x!='R_6_3',x!='K0',x)):
   for lang in ('all','en','fi'):
    v=[r for r in by[a] if lang=='all' or r['language']==lang];n=len(v)
    table[c][a+'/'+lang]=dict(n=n,C5=event(sum(r['group_corner'] for r in v),n),C5_b=event(sum(r['group_corner'] and r['b']>=110.904 for r in v),n),scalar=event(sum(r['b']>=110.904 and r['S2']<=66 for r in v),n),b=dist([r['b'] for r in v]))
  if c=='644':
   ts=sorted((r['trial'] for r in by['K0']),key=lambda t:hashlib.sha256(canonical([748000000,'saved644',t]).encode()).hexdigest());chosen=set(ts[:1024]);save('SAVED_ORDER.json',dict(algorithm='SHA256(canonical [748000000,saved644,trial]) ascending',trials=ts[:1024]))
 save('CORNER_LINEAGE.json',dict(report_only=True,cohorts=table,source_rows=pins))
 clock('stage0_corner_checkpoint');path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/packets.jsonl');agg=collections.defaultdict(list);short=collections.defaultdict(lambda:[0]*11);counts=collections.Counter();hh=hashlib.sha256()
 with path.open('rb') as f:
  for line in f:
   hh.update(line);head=line[:250]
   # JSON parse is streamed; no bulk copy or packet index is written.
   p=json.loads(line)
   if p['id'] not in ('K0','R_6_3'):continue
   r=gaps(p['S']);counts[p['id']]+=1
   for i in range(11):short[p['id']][i]+=r[i]
   if p['trial'] in chosen:
    assert r==literal(p['S']);agg[p['id']].append(dict(trial=p['trial'],language=p['language'],raw=r,removed=removed(p['S'])))
 save('saved_rows.json',{a:v for a,v in agg.items()},G)
 eye=load(ROOT/'results/gap_parity_signature_20261030/EYE_RECEIPT.json');out={}
 for a,v in agg.items():
  assert len(v)==1024
  for lang in ('all','en','fi'):
   vv=[r for r in v if lang=='all' or r['language']==lang];out[a+'/'+lang]={}
   for mode in ('raw','removed'):
    out[a+'/'+lang][mode]={}
    for title,lo,hi in [('2_12',0,11),('13_32',11,31),('33_64',31,63),('2_64',0,63)]:
     xs=[sum(r[mode][lo:hi]) for r in vv];out[a+'/'+lang][mode][title]=dict(distribution=dist(xs),mean=statistics.mean(xs),placement=rank(xs,sum(eye[mode][lo:hi])))
 saved=load(ROOT/'results/gap_parity_signature_20261030/EYE_PLACEMENTS_644.json')
 # Find pinned full-cohort means without depending on optional presentation shape.
 save('SAVED_GAPS.json',dict(groups=out,all4096_short_means={a:[x/counts[a] for x in v] for a,v in short.items()},all4096_n=dict(counts),pinned735_placement_hash=sha(ROOT/'results/gap_parity_signature_20261030/EYE_PLACEMENTS_644.json'),packets=dict(path=str(path),bytes=path.stat().st_size,sha256=hh.hexdigest()),seconds=time.monotonic()-start))
 clock('stage0_checkpoint');assert time.monotonic()-start<1500
if __name__=='__main__':run()
