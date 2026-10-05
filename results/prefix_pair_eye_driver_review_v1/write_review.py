import hashlib,json
paths=['scripts/prefix_pair_eye_screen.py','scripts/prefix_pair_unary_baseline.py','results/prefix_pair_window_enclosing_v1/harness.py']
h={p:hashlib.sha256(open(p,'rb').read()).hexdigest() for p in paths}
review={
 'status':'REVIEW_WITH_FIXES_BEFORE_RUN',
 'scope':'Source-only review. No first-eight input was opened or hashed; no raw, corpus, ninth, or private data was read.',
 'reviewed_sha256':h,
 'positive_checks':[
  'Outer process reads the frozen settings/gates and writes exclusive STARTED before a worker hashes or reads the isolated input.',
  'Worker verifies every source digest recorded in STARTED, then verifies the brief-pinned input digest and 8-body/914-label shape.',
  'The enclosing window selector covers nested, disjoint, and interleaved consecutive-return intervals; it sorts/deduplicates windows and bounds the actual enclosing span by 12.',
  'Domains are computed on each full body before slicing a window, preserving the body-start exception and adjacent-label rank-1 rule at absolute positions.',
  'Each window reaches a unary fixed point first and passes exactly those same domains to the pair solver. Windows are independent and do not imply a shared deck, key, or plaintext.',
  'Pair transition caps and 60-second process caps are represented as UNKNOWN; cap outputs are checked for discarded partial supports. Per-window JSON is written via a partial file then renamed.'
 ],
 'findings':[
  {'severity':'P1','location':'scripts/prefix_pair_eye_screen.py:80-85','issue':'The summary counts every INFEASIBLE_PAIR as a pair contradiction, even when the preceding unary fixed point already returned INFEASIBLE_UNARY. The driver then labels the run SCOPED_CONTRADICTION. This can attribute a unary exclusion to pair propagation.','fix':'Count/report pair contradictions only for windows whose unary status is NONEMPTY_UNARY_FIXEDPOINT; report unary-excluded windows separately. Derive final status from that filtered count.'},
  {'severity':'P1','location':'scripts/prefix_pair_eye_screen.py:103-104','issue':'The two strictness-control gates are checked only for status==PASS. The source does not enforce the supplied control sizes/witness counts (10,508 comparisons / 4,384 strict; 1,336 scope-qualified windows), nor that any qualifying strictness witness exists. A hollow PASS could allow the actual run without showing the advertised pair-over-unary benefit.','fix':'Validate the expected result fields and minimum counts (or pin exact receipt hashes) for both strictness controls before input access. Keep the whole-selected-window scope qualification explicit.'},
  {'severity':'P2','location':'scripts/prefix_pair_eye_screen.py:13-17,107-110','issue':'The unary baseline source is recorded in STARTED and checked by workers after marker creation, but it has no predeclared expected digest alongside the pair solver and window harness. This allows an unintended baseline edit before STARTED to become the accepted baseline.','fix':'Pin the reviewed unary baseline SHA in EXPECTED and validate it before writing STARTED.'}
 ],
 'gate_assessment':'Expected pair solver hash 4a2349... is pinned. Corrected scale receipt checks 12 selected, zero caps, and zero planted-retention failures per prior. Independent audit gate checks candidate hash. No input access occurred during this review.'
}
with open('results/prefix_pair_eye_driver_review_v1/review.json','w',encoding='utf-8',newline='\n') as f:json.dump(review,f,indent=2);f.write('\n')
print(json.dumps(review,indent=2))
