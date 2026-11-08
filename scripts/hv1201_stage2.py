from hv1201_model import *
from hv1201_harness import *
def menu():
 clock('stage2_menu_before_plants');rows=[]
 for name in('RTL','CARRY','A30','A26'):
  c=config(name);A=c['alphabet'];bits=c['AF_total_paid_bits']+A*math.log2(3);h=bits/math.log2(83/A);survlog=bits-1027*math.log2(83/A)
  proof={'RTL':'A common first letter in bodies [a] and [a,b] must have equal opening glyphs for every reset LTR encoder, even after arbitrary source or glyph renaming. Under RTL it is emitted at clocks0 and1 with different predecessor; the recorded concrete witness has unequal glyphs.','CARRY':'Bodies [a] and [a] have equal glyphs for every reset encoder under every key/source/glyph renaming. With carry and tau[a]=1 the concrete witness differs.','A30':'At common BOS phase the legal source image has30 distinct glyphs versus27; a bijective glyph/source renaming cannot change this cardinality.','A26':'At common BOS phase26 versus27 distinct source images cannot be bijectively renamed, but this host is a strict subset of the already testedA27 family, so it is dominated.'}[name]
  k,s=draw(c,1201105000);k.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9,tau=[1]*A);s=list(range(83));pt=[[0],[0,1]]if name=='RTL'else[[0],[0]];out=encode(c,k,s,pt)
  if name in('RTL','CARRY'):assert out[0][0]!=out[1][0]
  rows.append(dict(variant=name,rank=len(rows)+1,config=c,paid_bits=bits,counting_horizon=h,log2_expected_random_survivors_1027=survlog,counting_pass=h<700 and survlog<0,nonabsorption_proof=proof,separating_plaintext=pt,separating_ciphertext=out,status='REJECT_DOMINATED_SUBSET'if name=='A26'else'PENDING_CONTROLS',alphabet_order='abcdefghijklmnopqrstuvwxyzåäö 'if A==30 else ABC[:A],clock='M1-3 unchanged',source_mode=name if name in('A26','A30')else'A27'))
 write(R/'VARIANTS1201.json',dict(rows=rows,frozen_before_any_variant_plant=True,order=['RTL','CARRY','A30'],ranking='Reversible reading adapter cheapest, then cross-body memory, then larger Finnish alphabet; host plausibility only, no Eye outcomes used.',excluded_clock_designs='All DESIGNS1200; no M1-6 calls.',selector='S1199 frozen EN/FI tables and identity/reflection only; A30 projects å/ä to a,ö to o for score and A27v3, full A30 tokens retained for legality. A26 has no inserted spaces.'))
 checkpoint('stage2 host menu frozen before any variant plant')
if __name__=='__main__':menu()
