#!/usr/bin/env python3
import itertools,json,math
import study as s
w=json.loads((s.OUT/'witness.json').read_text()); st=s.initial(6); decoded=[[],[]]; us=s.actions(6,3)
for k,(left,right) in enumerate(w['outputs']):
    bits=[]
    for inv,h,old,face in ((st[0],st[2],st[4],left),(st[1],st[3],st[5],right)):
        # Recover the raw reader from the observed face using the inverse deck.
        possible=[]
        for q in (0,1):
            loc=2 if old>=0 and inv[old]==q else q
            if inv[face]==loc: possible.append(q)
        assert len(possible)==1
        bit=(sum(h)-possible[0])%2
        bits.append(bit)
    decoded[0].append(str(bits[0])); decoded[1].append(str(bits[1]))
    st,eq=s.loc_step(st,*bits,'LF4',True,us)
    assert int(eq)==s.MASK[k]
assert ''.join(decoded[0])==w['left_bits'] and ''.join(decoded[1])==w['right_bits'] and st[0]!=st[1]
# Additional smallest subset sizes; main already covers 4..7.
cells=0
for n in range(4):
 for m in range(n+1):
  for size in range(n+1):
   hits=sum(not(set(x)&set(range(m))) for x in itertools.combinations(range(n),size))
   assert hits==(math.comb(n-m,size) if size<=n-m else 0); cells+=1
s.save('additional_audit.json',{'witness_inverse_decoded_both_input_words':True,'replay_output_mask':True,'nonidentity_terminal':True,'supplemental_subset_n0_through_3_cells':cells,'subset_n0_through_7_cells':cells+s.support_check()['cells']})
