"""Independent physical validation, slow recount, empty saved-row table rebuild."""
from study621 import *
from second599 import verify
import audit611 as A
import run632 as R
import common599 as C
import study621 as U
import itertools

def main():
 clock('validation_before');checkseal('FREEZE.json')
 sel=json.loads((D/'SELECTION.json').read_text())['selected'];receipts=[];total=0;nulls=0;sample=[]
 stages=['physical','instrument','selection']+(['confirmation'] if (G/'confirmation').exists() else [])
 for stage in stages:
  clock(stage+'_replay_before');g=G/stage
  node('worker621.cjs',g/'jobs.json',g/'replay.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock(stage+'_replay_worker'))
  assert pin(g/'packets.jsonl')['sha256']==pin(g/'replay.jsonl')['sha256']
  original_count=0;chars=0;by={};counts=collections.Counter();packet_count=0
  # Stream complete source groups; only originals from a single trial retained.
  with (g/'packets.jsonl').open() as f:
   trial=None
   for line in f:
    p=json.loads(line);packet_count+=1
    if p['trial']!=trial:by={};trial=p['trial']
    if p['control']:
     T.S.null_verify(p,by[p['parent_id']]);nulls+=1
    else:
     by[p['id']]=p
     physical=stage in ('physical','confirmation') or p['id']==sel or counts[p['id'],p['language']]<2
     if physical:chars+=verify(p);original_count+=1
     counts[p['id'],p['language']]+=1
    if stage=='selection' and p['id'].removesuffix('_NULL') in ('K0','LF4_TC6','QT_TC6_3','R_2_0','R_8_2','R_41_3','G_16','G_41') and len(sample)<16:
     sample.append(p)
  total+=chars;receipts.append(dict(stage=stage,packets_replayed=packet_count,originals_independent_physical=original_count,characters_independent_physical=chars,all_null_constraints=True,replay=pin(g/'replay.jsonl')))
  clock(stage+'_replay_checkpoint')
 # Sixteen complete original/null blocks from the fresh selection, no pilot floors.
 assert len(sample)==16
 scores={(r['id'],r['trial']):r for r in T.rows(G/'selection/scores.jsonl')};audits=[]
 for p in sample:
  h=A.slow_detect(p['S']);assert h==p['H'];r=A.slow_floors(p['S'],h);saved=scores[p['id'],p['trial']]
  for k,v in r.items():assert saved[k]==v,(p['id'],k,saved[k],v)
  hits,opp=A.slow_lags(p['S']);assert hits==saved['lag_counts'] and opp==saved['opportunities']
  for b,(a,z) in zip(T.BINS,T.S.C.EDGES):assert saved['occupancy_'+b]==sum(hits[a:z])/sum(opp[a:z])
  audits.append(dict(id=p['id'],trial=p['trial'],passages=len(h),floor_hits=r['hits']));clock('slow_recount_'+str(len(audits)))
 # Fresh empty destination. Rebuild all numerical summaries, language splits,
 # supplementary metrics, and actual Markdown renderings from saved score rows.
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);oldD=C.D;C.D=empty;U.D=empty;R.D=empty
 rebuilt=[]
 for stage in ('selection','confirmation'):
  if not (G/stage).exists():continue
  rs=T.rows(G/stage/'scores.jsonl');n=128 if stage=='selection' else 512
  z=R.all_tables(stage,rs,n)
  if stage=='selection':R.curves(rs,z,json.loads((oldD/'STAGE2.json').read_text())['selection_cells']);assert U.select(z)['selected']==sel
  for p in empty.glob(stage.upper()+'*'):
   original=oldD/p.name
   if p.suffix=='.json':assert json.dumps(json.loads(p.read_text()),sort_keys=True)==json.dumps(json.loads(original.read_text()),sort_keys=True)
   else:assert p.read_bytes()==original.read_bytes()
   rebuilt.append(p.name)
 assert json.loads((empty/'DOSE_CURVES.json').read_text())==json.loads((oldD/'DOSE_CURVES.json').read_text());rebuilt.append('DOSE_CURVES.json')
 C.D=oldD;U.D=oldD;R.D=oldD
 nf=0
 for p in sorted((G/'finalizer').glob('*.summary.json')):
  expected=json.loads(p.read_text());rs=json.loads(p.with_name(p.name.replace('.summary.json','.json')).read_text());z=T.aggregate(rs,256)
  c=next(r['id'] for r in rs if r['id']!='K0' and not r['id'].endswith('_NULL'));branch=p.name[len(c)+1:-len('.summary.json')]
  v=finish(rs,z,c,branch if branch in ('FAILED_CONTROL','UNPOWERED','SELECTION_ONLY','NO_ELIGIBLE_CELL') else None)
  obj=dict(summary=z,verdict=v,table=table(z));assert json.dumps(obj,sort_keys=True)==json.dumps(expected,sort_keys=True);(empty/p.name).write_text(json.dumps(obj,sort_keys=True));nf+=1
 assert nf==310
 # Independent tiny finite McNemar cutoff enumeration and full-power replay.
 for n in range(1,7):
  cuts=R.criticals(n)
  for w in range(n+1):
   for l in range(n-w+1):
    p=sum(math.comb(w+l,j) for j in range(w,w+l+1))/2**(w+l)
    assert bool(w>=cuts[w+l] and w>l)==(w>l and p<=.05)
 power=json.loads((D/'POWER.json').read_text());assert R.full_power(9/64)==power['binding']
 save('REPLAY.json',dict(status='PASS',cohorts=receipts,originals_independent_reencryption_decode_characters=total,protected_null_constraints_checked=nulls,physical_scope='Every physical and confirmation original, every selected-cell selection original, and at least two EN/two FI fresh selection originals from every other cell/reference. Instruments not floor-aggregated; sampled physical checks only. Every null independently checked against histogram/opening/block/no-double constraints; complete deterministic transformation replay on every packet. Randomized protected-block nulls are not asserted to be legal ciphertexts under a parent cipher key, so applying that key to them would be an invalid validation.',slow_recount_blocks=len(audits),audits=audits,empty_table_rebuilds=rebuilt,empty_finalizer_rebuilds=nf,canonical_json_equal=True,power_recomputed_equal=True))
 clock('validation_checkpoint')
if __name__=='__main__':main()
