"""Lane1 ledger closeout, exact pending-file exclusions and owned bulk manifest."""
from common import *
import re
def fold():
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();added=[];records=[];deferred=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  m=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',p.name)
  if not m or int(m[1]) in [256,288,289,291,297]:deferred.append(dict(path=str(p.relative_to(ROOT)),reason='Explicit running-step path prohibition; content not read or hashed.'));continue
  b=p.read_bytes();h=hashlib.sha256(b).hexdigest();exists=h in text
  if not exists:
   content=re.sub(r'\]\(\.\./','](',b.decode());added.append(f'<!-- step304-closeout-fold sha256:{h} path:{p.relative_to(ROOT)} -->\n\n{content.rstrip()}\n\n<!-- /step304-closeout-fold -->')
  records.append(dict(path=str(p.relative_to(ROOT)),sha256=h,already_folded=exists,deleted=True));p.unlink()
 if added:text+='\n\n## Step304 closeout handoff fold\n\n'+'\n\n'.join(added)+'\n'
 ledger.write_text(text);save('LEDGER_CLOSEOUT_FOLD.json',dict(integrated=records,deferred=deferred))
def ledger():
 p=ROOT/'notes/IDEAS.md';text=p.read_text();summary='\n'.join([
 'On October 29, 2026, we compared nine Latin FIFO reader and action variants with two matched controls using fresh synthetic messages.',
 'LF4 and LF3 both passed the requested ten-measure coverage rule and lowered early returns in a main comparison of 128 fresh message groups.',
 'Neither reader produced the thirteen-character return or its complete pattern, and the small-action variant distorted the output distribution.',
 'The pattern-preserving controls also passed all ten coverage checks, so these results do not identify the Eye cipher.',
 'No readable Eye text appeared, and the next task is to keep persistent differences small while preserving the observed output distribution.'
 ])
 text=summary+'\n\n'+text.split('\n\n',1)[1]
 marker='## Step304 LF family joint card — October29,2026'
 assert marker not in text
 dev=read('DEVELOPMENT.json')['cells'];v=read('VERDICT.json')
 rows=['|Date /Tier /ID|Hypothesis and expected observation|Test|Result and limits|','|---|---|---|---|']
 rows.append('|2026-10-29 /Tier1 /304-theory|Reader alignment plus small support can permit13 returns without persistent-deck merger.|Exact guarded kernel, full-mask matrix product, N≤9 exhaustive controls.|**UNCLEAR as cipher; exact conditional ESCAPE.** No s,k-only probability exists; iid reference threshold s≤17, full-mask maximum1.56e−7 gives reference-only OBSTRUCTION. 8,075,808 guard cells and1,016,064 suffix ticks,0 mismatches; explicit hidden-action nonmerger toy. [Report](LF_FAMILY_JOINT_CARD_20261029.md).|')
 for a in ARMS:
  c=dev[a];floors='/'.join(str(x) for x in c['six_floors'].values());eligible=all(x>=2 for x in c['six_floors'].values())
  rows.append(f"|2026-10-29 /Tier1 /304-{a}|A fixed Latin reader/core variant retains structure and covers the published card.|16 fresh balanced matched groups, same source/key, six floors≥2 and no doubles; frozen coverage ranking.|**UNCLEAR as cipher; {'eligible' if eligible else 'floor failure'}.** Floors {floors}; {c['coverage_count']}/10 items; E8 median {c['E8']['median']:.6g}; S2 {c['S2']['median']:.6g};13-run/mask0/16; TC1 prefix bound does not preserve flatness. [Receipt](../results/lf_family_joint_card_20261029/DEVELOPMENT.json).|")
 for a,t in v['tests'].items():
  z=v['corner'][a]
  rows.append(f"|2026-10-29 /Tier1 /304-main-{a}|A selected fixed reader lowers E8 and covers all ten card items in a new main.|128 fresh matched groups,64EN/64FI, one-sided exact sign test vsK0, Holm2; block-preserving nulls and physical replay.|**MEASURED JOINT synthetic; UNCLEAR as Eye cipher.** Signs {t['positive']}/{t['negative']}/{t['ties']}; Holm p {t['Holm_p']:.12g};10/10 items, onset {z['hits']}/128;13-run/mask0/128, each one-sided95% upper .0231324. Nulls also cover10/10. No readable Eye text, SIGNAL or gate credit. [Report](LF_FAMILY_JOINT_CARD_20261029.md).|")
 rows.append('|2026-10-29 /Tier1 /304-controls|The coverage endpoint responds to a planted crossing; nulls expose specificity limits.|Separate32-group calibration and2048 fixed large-offset bootstrap controls;688 matched nulls; clean byte replay.|**PASS instrument / NOTHING for marginal discrimination from these nulls.** Actual Holm floor4.6566e−10;2043/2048 coverage detections, lower95% .994874. All1504 scientific packets audited;816 original packets physically re-encrypt. No source/encoder fitting to Eye scalars. [Audit](../results/lf_family_joint_card_20261029/INDEPENDENT_AUDIT.json).|')
 section=marker+'\n\n'+'\n'.join(rows)+'\n\nNumerical line: **9 candidate arms +2 controls;16 development /32 calibration /128 main groups;1504 scientific packets including688 matched nulls;LF4/LF3 JOINT under the requested marginal rule;0 observed13-runs or masks;0 readable Eye texts.** All settings and source/code pins were frozen; actual-input recovery remains unauthorized by this screen. A support-only law cannot identify LF4 long-run probabilities, and matched nulls retain10/10 coverage. Stage-specific exact scopes, the TC1 flatness failure, post-seal stratified interval refinement, independent physical/replay checks and access exceptions are preserved in the report.\n\n'
 text=text[:text.find('\n\n')+2]+section+text[text.find('\n\n')+2:];p.write_text(text)
def manifest():
 save('GENERATED_MANIFEST.json',dict(files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(GEN.rglob('*')) if p.is_file()],scope='Owned ignored bulk only; no other-lane result discovery or private input access.'))
def main():
 clock('5 before ledger and manifest');fold();ledger();manifest();clock('5 ledger and manifest checkpoint')
if __name__=='__main__':main()
