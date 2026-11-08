"""Independent literal C12 bank audit, no numeric Eye packet."""
from m104_1193_common import *
def main():
 clock('bank_independent_audit_before')
 banks={k:[json.loads(s)for s in(R/f'{v}1193.jsonl').read_text().splitlines()]for k,v in [('real','BANK'),('decoy','DECOYS')]}
 segments=[(list(range(9)),0,2),([0,1,2],2,12),([3,4,5,6,7,8],2,5),([3],5,12),([5],5,12),([4,6,7,8],5,9),([4],9,12),([6,7,8],9,12)]
 for b,es in banks.items():
  assert len(es)==1080 and len({tuple(e['letters'])for e in es})==1080
  for e in es:
   rows=e['letters'];assert e['alphabet']=='A27'and e['rung']=='C12'and len(rows)==9
   for s in rows:assert len(s)==12 and set(s)<=set(ABC)and'  'not in s
   for i in range(9):
    for j in range(i+1,9):
     k=24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5
     prefix=0
     while prefix<12 and rows[i][prefix]==rows[j][prefix]:prefix+=1
     assert prefix==min(k,12)
     for t in range(k+1,12):assert(rows[i][t-1],rows[i][t])!=(rows[j][t-1],rows[j][t])
   assert rows[0][3:5]!=rows[3][3:5]
 for a,b in zip(banks['real'],banks['decoy']):
  assert b['paired_real']==a['id']
  for x,y in zip(a['letters'],b['letters']):assert collections.Counter(x)==collections.Counter(y)
  for group,lo,hi in segments:
   assert collections.Counter(a['letters'][group[0]][lo:hi])==collections.Counter(b['letters'][group[0]][lo:hi])
   for q in group:assert b['letters'][q][lo:hi]==b['letters'][group[0]][lo:hi]
 inv=read(G/'bank_inventory.json');assert not inv['parse_faults'],inv['parse_faults']
 write(R/'BANK_INDEPENDENT1193.json',dict(status='PASS',entries=2160,body_strings=19440,tree_pairs=2160*36,per_body_histograms=1080*9,segment_histograms=1080*8,bank=[pin(R/f'{v}1193.jsonl')for v in('BANK','DECOYS')],inventory_files=len(inv['files']),parse_faults=0,scope='Independent direct string comparisons and counters; no Eye packet access; does not certify unknown numeric same-cell relations.'))
 write(R/'POWER_GENERATOR1193.json',dict(pinned_bank_generator=pin(G/'pinned/power_bank_at_generation.py'),pinned_source_generator=pin(G/'pinned/power_sources_at_generation.py'),power_source_seeds=list(range(1193500000,1193500004)),note='Power used this initial segment-shuffle generator before the later conservative source-form correction. Frozen engine and prefilter unchanged; all64outputs sealed before correctness grading.'))
 clock('bank_independent_audit_complete')
if __name__=='__main__':main()
