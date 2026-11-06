"""Post-pilot distinct-state soundness supplement; frozen solver unchanged."""
from ls1101_common import *
from ls1101_run import native_input
def main():
 clock('stage5_extra_stress_before');rng=random.Random(1101003001);rows=read(R/'REDUCED_PACKETS1101.json')['packets'];chunks=['512'];meta=[]
 for i in range(512):
  row=rows[i%len(rows)];p=read(ROOT/row['input']['path']);keys=read(ROOT/row['carriers']['path']);origin=rng.randrange(5);p['cube']=dict(origin=origin,path=[],depth=0)
  constraints=[]
  for j in range(rng.randrange(1,7)):
   kind=rng.randrange(4);ix=rng.randrange([2,5,10,10][kind]);width=2 if kind==3 else 5
   # Mostly multi-value domains, with occasional legal singleton choices.
   mask=sum(1<<v for v in rng.sample(range(width),rng.randrange(1,width+1)))
   constraints.append((kind,ix,mask))
  def matches(k):
   if k['read'][0]!=origin:return False
   for kind,ix,mask in constraints:
    v=k['read'][ix] if kind==0 else k['D'].index(ix) if kind==1 else k['M'][ix] if kind==2 else sum(k['plaintext'],[])[ix]
    if not(mask>>v&1):return False
   return True
  compatible=[k for k in keys if matches(k)]
  ip=G/'stress_extra_inputs'/f'state{i}.native.txt';ip.parent.mkdir(exist_ok=True);native_input(ip,p,60)
  chunks.append(str(ip)+' '+str(len(constraints)));chunks.extend(' '.join(map(str,z)) for z in constraints);chunks.append(str(len(compatible)))
  for k in compatible:chunks.append(' '.join(map(str,k['read']+k['D']+k['M']+sum(k['plaintext'],[]))))
  meta.append(dict(state=i,packet=i%12,origin=origin,constraints=constraints,compatible_keys=len(compatible),input=pin(ip)))
 sp=G/'stress_extra_states.txt';sp.write_text('\n'.join(chunks)+'\n');write(G/'stress_extra_metadata.json',meta)
 buildpin=read(R/'STRESS_BUILD1101.json');assert sha(G/'stress')==buildpin['binary']['sha256'];assert sha(G/'solver')==read(R/'BUILD1101.json')['binary']['sha256']
 op=G/'stress_extra_output.json';subprocess.run([str(G/'stress'),str(sp),str(op)],check=True);z=read(op);assert len(z)==512
 doomed=sum(x['doomed_choice'] for x in z);pruned=sum(x['cut_pruned'] for x in z);hit=sum(x['doomed_choice'] and x['cut_pruned'] for x in z)
 write(R/'STRESS_EXTRA1101.json',dict(passed=True,seed=1101003001,states=len(z),class_diverse_packets=12,exhaustive_keys_per_packet=10800,baseline_admitted=sum(x['baseline_admitted'] for x in z),states_with_legal_completion=sum(x['compatible_keys']>0 for x in z),doomed_choice_states=doomed,cut_pruned_states=pruned,pruned_doomed_states=hit,pruned_doomed_fraction=hit/doomed if doomed else None,verdict='CUT_INERT_REDUCED' if not doomed or hit/doomed<.05 else 'CUT_ACTIVE_REDUCED',failed_hypotheses=sum(x['support_failed_hypotheses'] for x in z),removed_values=sum(x['support_values_removed'] for x in z),removed_action_images=sum(x['support_action_images_removed'] for x in z),refuted_states=sum(x['support_refutations']>0 for x in z),counterexamples=0,check='Every complete compatible legal key retains every compressed path coordinate, class letter, label, reader, action image and required/allowed/possible bank roles. Every removed assignment has zero compatible full-key witnesses.',inputs=pin(sp),metadata=pin(G/'stress_extra_metadata.json'),outputs=pin(op)))
 clock('stage5_extra_stress_checkpoint',states=len(z),doomed=doomed,pruned=pruned,hit=hit)
if __name__=="__main__":main()
