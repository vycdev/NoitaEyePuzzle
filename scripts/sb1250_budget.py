"""Arithmetic parameter budget; explicitly not an identifiability theorem."""
from sb1250_common import *
clock('stage1_arithmetic');n=83;D=[1,0]+[0]*82
for k in range(2,84):D[k]=(k-1)*(D[k-1]+D[k-2])
base=math.log2(math.factorial(n));capacity=1027*math.log2(n);htext=1.5;rows=[]
for s in (2,4,8,16,24,32,48,83):
 count=sum(math.comb(n,k)*D[k]for k in range(s+1));h=math.log2(count)
 rows.append(dict(s=s,support_at_most_count=str(count),T_bits=h,B_bits=base,key26_bits=base+26*h,key27_bits=base+27*h,K_raw_capacity=capacity,unknown_q_known_capacity=capacity-1027*htext,unknown_q_free_capacity=capacity-1027*htext-base,full27_K_count_fits=base+27*h<=capacity,full27_unknown_count_fits=base+27*h<=capacity-1027*htext-base))
dump('INFORMATION1250',dict(utc=utc(),rows=rows,text_entropy_bits_per_character=htext,K_grid_ceiling=32,unknown_grid_ceiling=24,formula='N_s=sum_{k=0}^s C(83,k)*!k. B=log2(83!). AnchoredT0=I:26 residuals; actual all-moves-unknown family:27 residuals. Raw ciphertext upper bound1027log2(83). Lower rungs also have unknown q costing log2(83!).',qualifications=['Raw output alphabet bound is generous: source copying, repeated reset paths, and any no-double rule reduce information.','Parameterization overcounts common-factor representations; at s83 the B gauge removes83! and leaves27log2(83!) for the actual move tuple.','The generator samples a uniform permutation of a random s-set, allowing internal fixed points. It is supported on the counted family but is not uniform over all support<=s permutations.','These are necessary counting ceilings for full parameter labels under stated entropy assumptions, not sufficient identifiability, family exclusion, plaintext ambiguity, or impossibility of recovering a ciphertext-equivalent key.','Unprobed rows are certified freedom only when a legal alternative completion is explicitly replayed; unseen does not automatically mean freely permutable.']))
checkpoint('Stage1 information budget arithmetic')
