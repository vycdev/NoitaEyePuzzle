"""Separate fresh-fixture creator; exports solver inputs, keeps answers separate."""
from jf1190_stage2 import *
def shuffled_tail(ct,seed):
 rng=random.Random(seed);out=[]
 for row in ct:
  tail=row[49:].copy();rng.shuffle(tail);out.append(row[:49]+tail)
 assert out!=ct and all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out));return out

def main():
 phase,name=sys.argv[1:3];f=read(R/'DECODER_FREEZE1190.json')
 for p in[f['source'],f['reservations'],*f['source_files']]:assert pin(ROOT/p['path'])==p
 assert json.dumps(config(name),sort_keys=True)==json.dumps(f['configs'][name],sort_keys=True)
 rung=sys.argv[3]if len(sys.argv)>3 else None;clock('fresh_builder_start',phase=phase);gate=phase=='gate';count=4 if gate else 2;start=1190400000 if gate else 1190200000;nstart=1190450000 if gate else 1190250000;pp=[plant(start+i,name,f'{phase}_{name}_{i}','EN'if i%2==0 else'FI')for i in range(count)];items=[]
 for rr in([rung]if gate else['C12','R']):
  for isn in(False,True):
   for i,p in enumerate(pp):
    a=read(ROOT/p['answer']['path']);ct=shuffled_tail(a['ciphertext'],nstart+i)if isn else a['ciphertext'];tag=f'{phase}_{name}_{rr}_{i}'+('_null'if isn else'');ip=G/f'inputs/sealed_spec_{tag}.json';write(ip,spec(a,rr,ct));items.append(dict(tag=tag,rung=rr,isnull=isn,plant=i,input=pin(ip),answer=p['answer']))
 write(G/f'inputs/{phase}_descriptor.json',dict(name=name,phase=phase,items=items,answers_read_by_parent_only_after_all_outputs_sealed=True));write(R/f'{phase.upper()}_INPUT_SEAL1190.json',dict(items=items,all_generated_after_freeze=True,separate_creator_process=True,no_answers_exported_to_decoder=True,not_OS_enforced=True));clock('fresh_builder_complete',phase=phase)
if __name__=='__main__':main()
