"""Freeze proposals, novelty scope, admissions, root proof and selection first."""
from m108_1216_models import *
def main():
 clock('stage1_start');disk('stage1');assert read(R/'STAGE0_1216.json')['status']=='PASS'
 ds=designs();prior=list((ROOT/'notes').glob('MARATHON10[0-7]_*.md'))
 ledger=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json'];checks=[]
 patterns=PERSONAS+NAMES+[
  r'hexagonal.*(aperture|stencil).*83',r'fresnel.*(shutter|image|cipher)',r'tropical.*(guard|stencil|image)',
  r'ternary.*protonema',r'necklace.*(charge|atlas|image)',r'diophantine.*(edge|stencil|image)',
  r'saddle.*(refraction|image|atlas)',r'chord.*majority',
  r'(homophon|stencil|image.atlas|josephus|butterfly|pascal|cubic|swap.network|boustrophedon|spiral)']
 for j,pat in enumerate(patterns):
  targets=prior if j<8 else ledger
  p=subprocess.run(['rg','-n','-i',pat,*map(str,targets)],capture_output=True,text=True);assert p.returncode in (0,1)
  op=G/f'outputs/novelty{j}.txt';op.write_text(p.stdout);checks.append(dict(pattern=pat,matched_lines=len(p.stdout.splitlines()),matches=pin(op)))
 assert all(x['matched_lines']==0 for x in checks[:24]),checks[:24]
 dump('PERSONAS1216',dict(utc=utc(),personas=PERSONAS,prior_notes=[pin(x) for x in prior],checks=checks,one_executor=True,no_subagents=True,
  novelty_scope='Eight new complete geometric-atlas/stencil/state compositions in the reviewed repository; established arithmetic/automaton primitives credited. Eight conventional atlas compositions explicitly extensions. No worldwide novelty claim.',
  semantic_review='The broad mechanism search finds homophones, Josephus, cubic maps and mutable decks. Those broad ideas are not new. New credits concern the exact geometric atlas plus its ongoing source controller and reset contract, not merely their new titles.'))
 dump('HOSTS1216',dict(utc=utc(),count=16,new_complete_hosts=8,extensions=8,hosts=ds,implementation=pin(ROOT/'scripts/m108_1216_models.py'),
  mechanics='Exactly16 orientation values, log2(16)=4 bits; public rules/tables add zero fitted bits. Arbitrary83! naming is separately counted, never waived.',
  framing='Use existing sealed marker-omitted packet boundaries verbatim. No scanning or alternative segmentation.',
  retention='After fresh admission and disclosed root screens: at most3 admitted hosts, EyeSURVIVES first, then fewer mechanical bits, then frozen proposal order. UNKNOWN follows SURVIVES, before REJECTS. If all admitted reject Eye, retain none and go to Stage5.',
  lineage_separation='All16 remove the AF bank, rank/period menu, public body charts and fixed suffix detent equation simultaneously. No S2/CARRY carry skeleton or STERN17/BEATTY17/COSTAS19 schedule. A27 source text and declared public segment entrances alone are retained.'))
 keys=16*math.factorial(83);logn=math.log2(keys);loss=math.log2(83/27)
 dump('COUNTING1216',dict(utc=utc(),mechanical_keys=16,mechanical_bits=4,naming_keys=str(math.factorial(83)),nominal_keys=str(keys),total_bits=logn,
  expected_log2_255=logn-255*loss,expected_log2_1027=logn-1027*loss,rule='COUNTGATE nominal upper count must cover255 random-channel cells, and be below one at1027; require both inequalities. Not an identifiability theorem; aliases retained.',pass_counting=logn>=255*loss and logn<1027*loss))
 dump('ADMISSION_FREEZE1216',dict(utc=utc(),sources=pin(R/'SOURCES1216.json'),host_freeze=pin(R/'HOSTS1216.json'),
  n_each_language=200,source='Two fresh panel books per language, alternating; same segmented word-boundary/tree/mask/copied-core law. No optimization against profile targets.',
  features=['K','d1-4','d5-8','d9-16','d17-24','d25-36','d37-48','same_side','cross_side','A_A','B_B','A_B','post49_copied_isomorphs'],
  targets=[50,3,8,12,16,9,2,28,22,4,29,17,18],bands='Coordinatewise empirical2.5/97.5% inverted-CDF; every target must be inside both EN/FI bands, >=10/200 inside all bands with exact49mask per language.',
  unary='Existential occupied-image intersection at different bodies and neighbouring pre49 clocks, using exactly reachable state sets and histories. A verified two-history encoding witnesses F, per UNARY_SCREEN1100.',
  labelling_invariant='One complete joint physical witness: all83 glyphs, no adjacent doubles, all36 exact opening forks, exact49mask and all18 copied-core isomorphs. At most60s construction per host; caps UNKNOWN, not rejected cipher.',
  root='For each of16 legal orientation keys: intersect each observed glyph inverse-name domain with the union of occupied images over every reachable state at every cell. Empty domain or failed Hall matching rejects key. All16 rejected means exact exclusion of this host. Survivors are only necessary-filter witnesses.',
  root_controls=200,root_control_source='Fresh independent iid A27 full-length source/key packets, no conditioning; all must survive; all16 keys tested including generating key.',
  Eye_exposure='Stage2 only, disclosed design selection: Eye and8 sealed1209 parents, after this freeze is pushed. No plaintext fit or held-out claim.',
  EYE_CONTRAST='Eye survives and >=6/8 parents reject, OR Eye rejects and >=6/8 parents survive.',
  future='Decoder controls, fresh1800s bilingual pilots + structural null; >=1007/1027 on both. Then separately pushed4+4gate, all outputs sealed before answers. Eye recovery requires owner gate. Stage5 exact legality is separately authorized.'))
 proof='''# ROOT_SOUNDNESS1216\n\nFor a fixed host and orientation, let R(b,t) be every state reachable at the cell before reading its source symbol, with the declared resets. Compute R by exact finite-state forward reachability over all27 letters; the union can be computed without any ciphertext. Let I(b,t) be the union of the83-card sites emitted by all states in R(b,t) and all27 letters. A legal key must assign each observed glyph g a single inverse name x_g in I(b,t) at every occurrence of g. Consequently the intersection D_g over its occurrences contains x_g. Inverse names are distinct because sigma is a bijection. Empty D_g or absence of a full injective matching is necessary UNSAT. Every orientation is exhausted; no permutation cache or AF identification is imported. Successful matching is only a relaxation, since it forgets a common source/state path. The first failing intersection is a replayable rejecting constraint for that orientation, not necessarily a globally minimal core.\n'''
 (R/'ROOT_SOUNDNESS1216.md').write_text(proof)
 with (ROOT/'notes/MARATHON108_20261109.md').open('a') as f:f.write('\nStage1 freezes16 complete hosts:8 scoped new geometric image-atlas/state compositions and8 explicitly credited extensions, from8 unused persona domains. Each pays exactly4 mechanical bits plus83! naming. All remove the AF/rank/body-chart/frozen-detent suffix interface. Root proofs and the thirteen-feature bilingual admission rule (including post49 copied-isomorphs) are fixed before any plant or Eye parse.\n')
 clock('stage1_complete');checkpoint('stage1 HOSTS1216 sixteen complete hosts and prospective admission root freeze')
if __name__=='__main__':main()
