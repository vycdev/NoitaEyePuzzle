"""Add only the RETWIDTH fact and requested conditional solver-lane line."""
from rw1264_common import *
def main():
 clock('handoff_before');s=read(R/'SUMMARY.json');c=read(R/'CORRECTNESS.json');p=ROOT/'notes/EYE_FACTS.md';text=p.read_text()
 if 'Controlled measurement — RETWIDTH1264' in text:
  print('RETWIDTH fact already present; preserving it.');return
 n=max(map(int,re.findall(r'^(\d+)\. ',text,re.M)))+1
 if s['pilot_passed']:
  m=read(R/'MAIN.json');v=m['rejected_both_languages'];values=[]
  for k in KINDS:
   cells={r['lang']:r['primary'] for r in m['cells'] if r['kind']==k}
   a,b=cells['en'],cells['fi']
   values.append(f"{k} EN{a['central95']}/FI{b['central95']}, corrected p{a['p_bonferroni14']:.6f}/{b['p_bonferroni14']:.6f}")
  result='; '.join(values)+'. Reject in both languages: '+(', '.join(k for k in KINDS if v[k]) or 'none')+f". Smallest tested width not rejected: {m['smallest_tested_width_not_rejected']}."
 else:result='Frozen W4/C0nd power pilot fails; no main law placement and no width floor.'
 fact=f'''{n}. **Controlled measurement — RETWIDTH1264:** {s['answer']} Eye whole-interval S3-deduplicated G2/G3/G4=5/5/13; U G4=12 and backbone G4=13. Control: two fresh natural-prose works per language, exact1262 no-double-conditioned L1249/W4/W6/W8/W12/W16/C0nd laws, simultaneous1263 S3+opening source projection;4,096 packets/law/book,8,192/language/law. Primary G4 only; one-sided upper plus-one tails, ties included; Bonferroni14 and corrected p<.01 required in both languages. Central95% and corrected EN/FI placements: {result} The7,168-packet pilot passes its frozen80% rule in each language;280known-key plants/5,040windows,512historical1263 replay packets and every independent counter pass. These are **source/key-prior placements, not hard family exclusions**: the18S3 windows are candidate patterns selected from the eyes, not authenticated literal copies, and1251 forbids their full literal conjunction. Width is support of perturbation T after common+1, not full move U; untested widths/priors remain open. Source step1264. No readable Eye text, fitted key, Eye decoder or recovery-gate credit. [Report](RETWIDTH_20261110.md), [frozen protocol](../results/retwidth_1264_20261110/PROTOCOL.json), [main](../results/retwidth_1264_20261110/MAIN.json).

'''
 heading='## Constraints for the solver lanes\n\n';assert text.count(heading)==1
 line=f"- **RETWIDTH1264, conditional on the tested prose/key priors:** {s['follow']}. No law meets the both-language rejection rule; this source/key-prior result supplies no hard solver cut. See fact{n}.\n\n"
 text=text.replace(heading,fact+heading+line)
 p.write_text(text)
 dump('HANDOFF',dict(fact_number=n,constraint=s['follow'],source_key_prior_only=True,edited='notes/EYE_FACTS.md',new_fact_entries=1,new_solver_lines=1))
 clock('handoff_checkpoint',fact_number=n)
if __name__=='__main__':main()
