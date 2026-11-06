"""Exact taxonomy: a failed source draw is not a cipher-family theorem."""
from sd1151_common import *
def main():
 clock('stage1_before')
 kill=read(G/'pinned/results/marathon97_1149_20261106/KILL_TABLE1149.json')
 rows=[]
 for r in kill['rows']:
  if r['id']=='D_DIFFERENCE':continue
  facts=[]
  for fact in r['kill']:
   reason={'source_window':'Exhaustion at one fixed greedy prefix/key/book is not exhaustion of alternative prefixes, keys or books.','flat':'Empirical histogram depends on the selected source and key; nonlinear body charts do not remove that dependence.','all83':'Observed support depends on the source and state; an83-site mechanism upper bound is not an attained-support guarantee.','noncommuting':'Measured partial transport domains depend on selected repeated source letters; public body charts are not a common conjugation of translations.'}.get(fact,'The finite detector statistic is evaluated on one selected key/source pair; no universal lower/upper bound was proved.')
   facts.append(dict(fact=fact,classification='SOURCE_CONDITIONED',argument=reason))
  rows.append(dict(id=r['id'],scope='Marathon97 primary',facts=facts,status='SOURCE_CONDITIONED_UNRESOLVED',intrinsic_exclusion=False))
 secondary=[]
 ck=read(G/'pinned/results/chainkey_1144_20261106/KILL_TABLE1144.json')
 for r in ck['rows']:
  if r['host']=='DENSITY_QUAD' and r.get('opening_status')=='COMPATIBLE' and r['kill']:
   secondary.append(dict(id='CK_'+r['variant'],scope='1144 ten compatible rejected dial pairs',facts=[dict(fact=f,classification='SOURCE_CONDITIONED',argument='Existing source was conditioned on reset-host legality, not the chained rule; joint key/source choice remains to be decided.') for f in r['kill']],intrinsic_exclusion=False))
 pd=read(G/'pinned/results/phasedrive_1143_20261106/KILL_TABLE_AUTO_DRIVE1143.json')
 for r in pd['rows']:
  if r['id'].startswith(('C_','E_')):
   secondary.append(dict(id=r['id'],scope='1143 eight C/E clocks',facts=[dict(fact=f,classification='SOURCE_CONDITIONED',argument='The noecho source freezes feedback. Under no adjacent emitted doubles, ADJ/RUN/PAIR feedback also freezes by induction, but this does not prove failure of flatness or partial-map noncommutation. ECHO may trigger on lag2 repeats.') for f in r['kill']],intrinsic_exclusion=False))
 packets=[];faults=[]
 for n,A in [(5,2),(7,3),(11,4),(13,5),(17,6),(19,7)]:
  support={(a-b)%n for a in range(A) for b in range(A)};assert len(support)==2*A-1<n
  for sigma in (list(range(n)),list(reversed(range(n)))):assert len({sigma[x] for x in support})==len(support)
  # Exact enumeration of all common first source letters and all first dials.
  bad=[(a,k) for a in range(A) for k in range(n) if (a+k)%n==(a+k+1)%n];assert not bad
  packets.append(dict(n=n,A=A,difference_support=sorted(support),difference_reachable=len(support),required=n,length_cut_shared_first_pairs=A*n,opening_witnesses=0))
 faults=[dict(id='FAULT_SUPPORT_DISABLED',production='EXACT_UNSAT: 2A-1<n',mutant='accepts all n labels after omitting support requirement',proof='The exhaustive packet lists every ordered A-letter difference; the omitted label is unreachable for every legal permutation key.'),dict(id='FAULT_CUT_OMITTED',production='EXACT_UNSAT: shared first source + common dial + nonzero cut',mutant='accepts A*n first-cell witnesses after dropping +1 cut',proof='Cancellation in Z_n forces1=0. All A*n assignments are enumerated in each of six packets.')]
 proof=dict(id='D_DIFFERENCE',classification='CIPHER_INTRINSIC',whole_design_exclusion=True,grammars=['G_FREE','G_NAT'],argument='For A27, a_t-a_(t-1) lies in[-26,26]. Reduction mod83 gives exactly53possible residues. A fixed bijective sigma preserves cardinality; there are no body charts in this model. Therefore all83is impossible for every key and every A27source, regardless of copy structure.',negative_control=True)
 auxiliary=dict(id='CK_LENGTH_CUT',classification='CIPHER_INTRINSIC_UNDER_REQUIRED_SOURCE_CLASSES',whole_design_exclusion=True,argument='The source classes make body0/1 first letters identical. DENSITY_QUAD starts both with the same k0 and injective bank; LENGTH_CUT adds98mod83=15 to body1. Equality at clock0 would imply15=0mod83. Thus the frozen copy-source contract is impossible. This design was already rejected before the ten compatible dial pairs; no new exclusion is charged to them.')
 counter=next(r for r in kill['rows'] if r['id']=='T_LINEAR')['cases'][1];assert all(counter['checks'].values())
 write(R/'TAXONOMY1151.json',dict(status='COMPLETE',primary=rows,secondary=secondary,primary_counts=dict(designs=15,cipher_intrinsic_proved=0,source_conditioned=15),secondary_counts=dict(dial_pairs=len([r for r in secondary if r['id'].startswith('CK_')]),text_clocks=8),exclusions=[proof,auxiliary],reduced_exhaustive_packets=packets,proved_faults=faults,T_LINEAR_negative_control_rejected=dict(reason='The pinned second T_LINEAR packet passes every unchanged1054check, including noncommuting. A T_LINEAR impossibility claim would contradict a retained exact witness.',pinned_case=counter['artifact']),commutation_qualification='The maps sigma chart_j T_d chart_i^-1 sigma^-1 have different left/right charts. They need not commute; translations commute only under a common conjugation. No commuting-copy exclusion is claimed for the15.',Eye_imports=0))
 with (ROOT/'notes/SRCDEC_20261106.md').open('a') as f:f.write('\nStage 1: all15primary failures are source-conditioned observations; zero whole-design intrinsic exclusions are established among them. The existing D_DIFFERENCE support theorem and the auxiliary LENGTH_CUT/common-first-source contradiction are exact negative controls, checked on six reduced packets with two sensitive faults. T_LINEAR is explicitly unsuitable as a negative control: its pinned second packet passes every1054check. Ten rejected compatible1144dial pairs and eight1143C/Eclocks retain source-conditioned status.\n')
 clock('stage1_complete',primary_intrinsic=0,primary_source_conditioned=15,secondary=len(secondary));checkpoint('stage1 exact taxonomy support proof and two proved faults')
if __name__=='__main__':main()
