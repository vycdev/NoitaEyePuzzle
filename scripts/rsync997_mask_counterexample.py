"""A synthetic exact-order3 counterexample; no Eye packet access or fit."""
from rsync997_common import *
def main():
 n=1027;base=[10]*n;delta=[];wanted=[(1+t%2) if(24<=t<28 or 32<=t<36)else 0 for t in range(n)]
 for t,d in enumerate(wanted):delta.append(d-sum(delta[max(0,t-3):t]))
 alt=[a+d for a,d in zip(base,delta)];assert min(alt)>=0 and max(alt)<27
 def encode(p):return[(3*t+sum(p[max(0,t-3):t+1]))%83 for t in range(len(p))]
 a,b=encode(base),encode(alt);assert[(x!=y)for x,y in zip(a,b)]==[bool(d)for d in wanted]
 assert all(x!=y for row in[a,b]for x,y in zip(row,row[1:]));assert set(a)==set(b)==set(range(83))
 assert[a[t]==b[t]for t in range(49)]==MASK
 differences=[t for t in range(n)if base[t]!=alt[t]];assert 32 not in differences and 28 in differences and max(differences)>1000
 # Every individual window coordinate is injective; its coefficient is1 mod83.
 # The inverse recurrence produces continuing differences after agreement.
 write(R/'MASK_COUNTEREXAMPLE997.json',dict(label='BURST_SKELETON_NOT_IDENTIFIED',model='c[t]=(3*t+sum(p[max(0,t-3):t+1])) mod83, fixed zero padding.',family='Progressive FC3, also clocked shift-register SY3 extension',k=3,alphabet=27,output_labels=83,each_window_coordinate_injective=True,clock_permutation='rho(x)=x+3 mod83',source='p0[t]=10; choose delta_p[t]=desired_delta_c[t]-sum(previous3 delta_p); p1[t]=10+delta_p[t].',source_difference_count=len(differences),source_differences_first49=[t for t in differences if t<49],source_difference_range=[min(delta),max(delta)],ciphertext_disagreements=[t for t,d in enumerate(wanted)if d],all_83_labels_in_each=True,no_adjacent_doubles=True,plaintexts_sha256=[digest(base),digest(alt)],ciphertexts_sha256=[digest(a),digest(b)],meaning='Even coordinatewise injectivity plus the exact49-tick mask,83 occupied labels and no adjacent doubles do not force the two-edit plaintext form. The isolated-single-edit assumption remains essential.',actual_packet_access=False,new_eye_law_application=False,recovery_gate_credit=0))
 print(canon({k:v for k,v in read(R/'MASK_COUNTEREXAMPLE997.json').items()if k not in['plaintexts_sha256','ciphertexts_sha256']}))
if __name__=='__main__':stage('stage1_synthetic_mask_counterexample',main)
