"""Supplemental independent table replay for every generated research plant.
No sweep/native/controller imports. V1 developmental controls remain uncredited.
"""
from m69_986_common import *
import m69_986_reference as V
import m69_986_source as S

def main():
 clock('all_plant_replay_before');qs=read(R/'PROPOSALS986.json')['proposals'];rows=[]
 for j,q in enumerate(qs):
  for i in range(4):
   seed=random.Random(986100000+j*100+i).randrange(q['seed_begin'],q['seed_end']);src=S.packet('A27',[4980,2917][i%2],986110000+j*100+i);ct=V.codec(j,seed,src['plaintext']);assert V.codec(j,seed,ct,True)==src['plaintext'];facts=V.facts(ct,src);assert facts['shifted_copies']==18;assert V.provenance(src)==1027
   rows.append(dict(kind='HARD_MECHANISM_CONTROL',proposal=j,seed=seed,table_sha256=digest(V.tables(j,seed)),ciphertext_sha256=digest(ct),characters=1027,reencrypts_exactly=True,source_provenance=True,opening_forks=36,shifted_copies=18,credit='Developmental mechanism verification only. Native/independent equality is recorded in SCREEN; this pass reconstructs the public seed definition independently.'))
 for k,control in enumerate(read(R/'PREFIX_FILTER_CONTROLS.json')['rows']):
  j=control['proposal'];i=k%4;seed=control['seed'];src=S.packet('A27',4980,986160000+100*j+i);ct=V.codec(j,seed,src['plaintext']);assert V.codec(j,seed,ct,True)==src['plaintext'];assert V.provenance(src)==1027;facts=V.facts(ct,src);assert facts['shifted_copies']==18
  a,b=control['range'];expected=[x for x in range(a,b)if V.codec(j,x,ct,True)is not None];assert expected==control['expected']==control['hits']
  rows.append(dict(kind='PREFIX_FILTER_CONTROL',proposal=j,seed=seed,table_sha256=digest(V.tables(j,seed)),ciphertext_sha256=digest(ct),characters=1027,reencrypts_exactly=True,source_provenance=True,opening_forks=36,shifted_copies=18,seed_range=[a,b],independently_recovered_seed_set=expected,credit='Developmental three-seed exact-prefix-filter verification only; no recovery-gate credit.'))
 for path in sorted((G/'answers').glob('*.json')):
  if not path.name.startswith(('pilot_','pilot2_','gate_')):continue
  ans=read(path);inp=read(G/'inputs'/path.name);j=inp['proposal'];seed=ans['seed'];text=ans['source']['plaintext'];assert V.provenance(ans['source'])==1027;ct=V.codec(j,seed,text);assert ct==inp['ciphertext'];assert V.codec(j,seed,ct,True)==text;facts=V.facts(ct,ans['source']);assert facts['shifted_copies']==18
  rows.append(dict(kind='V1_ABORTED_UNCREDITED'if path.name.startswith('pilot_')else'PILOT_V2'if path.name.startswith('pilot2_')else'OWNER_GATE',name=path.name,proposal=j,seed=seed,table_sha256=digest(V.tables(j,seed)),ciphertext_sha256=digest(ct),characters=1027,reencrypts_exactly=True,source_provenance=True,opening_forks=36,shifted_copies=18,credit='No recovery credit for V1; final replay checks its encoder data only.'if path.name.startswith('pilot_')else'Credited recovery sets are independently checked in RECOUNT.'))
 write(R/'ALL_PLANT_REPLAY.json',dict(label='PASS',rows=rows,plants=len(rows),characters=1027*len(rows),classes=dict(collections.Counter(r['kind']for r in rows)),imports_no_sweep=True,independence='Separate Python PRNG/table/card-position implementation from native census; same executor. V1replay adds no gate or recovery credit.'))
 clock('all_plant_replay_checkpoint',plants=len(rows),characters=1027*len(rows))
if __name__=='__main__':stage('all_plant_replay',main)
