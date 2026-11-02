from b2_crib_rung_common import *

def run(stage):
 checkpoint('stage1_freeze_before' if stage=='crib' else 'stage3_freeze_before')
 paths=[p for p in sorted((ROOT/'scripts').glob('b2_crib_rung*.py')) if p.name!='b2_crib_rung_check.py']+[R/'search919.cpp',S/'independent898.py',S/'search898.cpp',S/'checker898.py',D/'plan904.py',D/'filler904.py',D/'nulls904.py',D/'source759_904.cpp',D/'detect759_904.cpp',B/'BOOKS.json']
 if stage=='crib':
  text='''# Frozen B2 crib-mode experiment, step919

Frozen before fresh plants. B2 is unchanged898:83 cards, A27/A30, six keyword symbols, stable keyword-column route, nonzero affine multiplier/offset, delayed3 action. All six symbols and affine labels unknown. No language score or readability rule. Input-only native search enumerates every stable-order keyword for every exact warmup route/affine survivor, decodes physical card paths, rejects illegal readers and crib mismatches, and emits EVERY full legal consistent key and full plaintext. Duplicate physical keys are not collapsed. A capped search supplies only lower-bound counts and no zero/exhaustion claim.

Public Eye-exposed framing only: nine lengths98/102/117/101/136/123/118/119/113 and904 opening tree, openings-only word windows. No raw Eye files or Eye fitting. Sources902 unchanged disjoint T/C/H/P sets. Pilot4/A from H, seed919020000+100*A+i. Gate4/A from P, seed919030000+100*A+i. Source generation and key seed+1 unchanged904. Null904 isomorph/histogram/fixed-opening-preserving kernel, seed+10000. It has no supplied plaintext. This tests this finite null kernel, not every null distribution.

Lengths6,8,12,16,24,32,48. OPEN_L supplies body0 firstL characters. OPEN_SHARED_L supplies identical firstL text only to bodies whose frozen first-fork depth from body0 is at leastL: bodies0/1/2 throughL24; body0 alone at32/48. Two-character root shared with other bodies does not certifyL>=6. Repeated headers do not multiply independent information. OFFSET_L supplies body0 substring at any start0..15 (union searched,4-bit menu charge). Planted offsets=(5*i+3)%16. No other plaintext or keyword entries supplied. Full ciphertext legality is always required.

Each crib search total120s including warmup. Nested prefixes are searched at6 then filtered: a completed exhaustive6-prefix list contains every longer-prefix consistent key, so saved full decryptions give exact counts at everyL. OPEN_SHARED uses same exhaustive superset. OFFSET searches the union of16 six-prefix positions once, then filters every longerL; caps remain UNKNOWN at all lengths even if no hits. Offset route is reported separately and cannot disqualify an independently completed OPEN route. No rescue tuning on pilot/gate answers. At most one search worker; total numerical time45minutes, awake3.5hours from16:12:23Z, with verification reserve.

Pilot perplant true+three distinct wrong openings from the other H book. Distinct wrong six-prefix strings sampled before searching, no solver-based filtering. One isomorph-preserving null perplant tested with all four cribs. Three fault controls perplant: single character at position5 altered modA; off-by-one uses actual positions1..6 incorrectly at0..5; wrong-alphabet uses the other legal alphabet and the same visible six characters (unrepresentable letters are impossible constraints). Each fault must give zero exhaustive consistent keys or FAILED_CONTROL. True crib must recover planted key/text. The prompt asks three wrong cribs perplant (12/A) and also16/16 wrong controls: report12 natural wrong trials plus4 single-character faults=16, keeping all categories separate. Null true-crib trials4/A, with16/A all-menu trials also reported.

L* is the smallest OPEN length with4/4 >=98% plaintext recovery, all differences certified by legal-key exact re-encryption,12/12 natural wrong+4/4 single-fault rejections and4/4 null true-crib rejections (also require all16 null menu trials zero). All three fault families must pass. Supplied guessed text is counted as side information; this is a CRIB route, not ciphertext-only recovery. If noOPEN length separates, CRIB_WALL; if primary pilot cannot run within budget, UNPOWERED and no gate. Offset caps affect only OFFSET scope and are explicitly reported INCOMPLETE.

Freeze fresh GATE.md before generation. M64 perplant, randomized menu order seed+30000; true prefix plus63 distinct wrong H-source openings, deduplicated atL*. Draw wrong seeds+20000+j, alternate H books; exclude the true prefix to enforce the definition of wrong. No search-conditioned rejection. Same64 menu on paired null. Pass separately/A:>=3/4 plants recover >=98%, every residual equivalence certified, full re-encryption, true menu entry alone admits a key; every wrong/null entry zero, no caps. Exact recovery gives trivial equivalence witness; no blanket plaintext uniqueness theorem claimed. Seal ALL cohort outputs before evaluator opens any answer files, same-executor procedural separation without OS-enforced experimenter blindness.

Labels:no weights. CRIB_GATE_PASSES peralphabet; CRIB_NEEDS_L if successfulL*>24; CRIB_WALL; UNPOWERED; FAILED_CONTROL; BUILD_BLOCKED; INCOMPLETE. Report empty cases. No actual Eye run in this task. Independent898 physical checker verifies every emitted key and saved row; a separately written checker verifies exact warmup survivor sets and stable-order completion counts as completeness receipts, then rebuilds labels.

## Analytic forecast (heuristic, not a bound)
Uniform independent wrong-key plaintext gives E_spurious=(A^6*6806-1)/A^L. Actual full-message legality makes this a loose planning heuristic; repeated text, cipher dependencies and natural crib frequencies invalidate independence. OPEN_SHARED has the same nominal information because deterministic reset duplicates known headers. OFFSET multiplies by16. A menu ofM guesses charges log2(M) bits (64=>6); an offset/menu union charges log2(16M),64=>10. Full nominal entropies41.261916/42.173935bits. Effective per-character nominal constraints log2(27)=4.754888/log2(30)=4.906891bits. No analytic forecast substitutes for exhaustive counts.

|A|L|OPEN/SHARED expected spurious|OFFSET expected spurious|
|---:|---:|---:|---:|
'''
  for A in [27,30]:
   for n in LS:
    e=(A**6*6806-1)/A**n;text+=f'|{A}|{n}|{e:.8g}|{16*e:.8g}|\n'
  path=R/'CRIB_MODE.md';freeze=R/'CRIB_FREEZE.json'
 else:
  pilot=read(R/'PILOT.json');eligible={a:x['Lstar'] for a,x in pilot['alphabets'].items() if x['eligible']};assert eligible
  text='# Frozen B2 crib gate, step919\n\n'+f'Eligible alphabet/L*: {canon(eligible)}. '+'''All CRIB_MODE.md settings and source/solver pins remain fixed. Four fresh plants peralphabet from the two P books, seeds919030000+100*A+i. M64 distinct prefix cribs perpacket: true opening plus63 wrong H-book openings, deterministic pre-search menu generation as frozen; same menu on four paired904 isomorph-preserving nulls. Every entry exhausts full six-symbol B2 at120s cap, no score or readability rule. All16 packet outputs sealed before any answer is opened. Success peralphabet:at least3/4 >=98% recoveries with full exact re-encryption and certified residual equivalence, true crib the only menu entry admitting any key on successful plants, all wrong/null entries zero and complete. Any cap is a failure for gate, UNKNOWN for zero/exclusion. Exact recovered text is required when the fitted class is trivial. Full ciphertext legality and saved key witnesses checked independently. No Eye inputs or run in this task. M64 charges6bits beyond the crib; OFFSET is not the gate route.\n'''
  path=R/'GATE.md';freeze=R/'GATE_FREEZE.json'
 assert not path.exists() and not freeze.exists();path.write_text(text);paths.append(path)
 write(freeze,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={str(p.relative_to(ROOT)):sha(p) for p in paths},protocol_sha256=sha(path),before_new_plants=True))
 checkpoint('stage1_frozen' if stage=='crib' else 'stage3_frozen',protocol_sha256=sha(path))
if __name__=='__main__':run(sys.argv[1])
