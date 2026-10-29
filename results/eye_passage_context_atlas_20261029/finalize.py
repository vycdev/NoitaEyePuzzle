#!/usr/bin/env python3
"""Produce public tables and manifest from the already sealed owned atlas."""
import collections, hashlib, importlib.util, json, pathlib
P=pathlib.Path(__file__).resolve().parent; root=P.parents[1]
spec=importlib.util.spec_from_file_location('atlas286',P/'atlas.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
raw=(P/'generated/atlas_sealed.json').read_bytes();seal=json.loads((P/'SEAL.json').read_bytes()); assert hashlib.sha256(raw).hexdigest()==seal['sha256'];o=json.loads(raw);assert len(o['rows'])==18
(P/'ATLAS.json').write_text(json.dumps(o,sort_keys=True,separators=(',',':'))+'\n')
rs=o['rows'];counts=collections.Counter(r['length'] for r in rs)
extra=['| ID | prefix | preceding termination | left reset termination | right reset termination |', '| --- | ---: | --- | --- | --- |']
for r in rs:
 def term(x):
  if x['kind']=='boundary':return 'boundary (source '+str(x['source_end'])+', target '+str(x['target_end'])+')'
  if x['kind']=='mismatch':return 'mismatch '+str(x['source'])+'→'+str(x['target'])
  return 'pattern conflict '+str(x['next_source'])+'→'+str(x['next_target'])
 extra.append('| '+r['id']+' | '+str(r['common_reset_prefix']['index'])+' | '+term(r['preceding_termination'])+' | '+term(r['left']['reset']['termination'])+' | '+term(r['right']['reset']['termination'])+' |')
fl=[]
for r in rs:
 for side in ('left','right'):
  x=r[side]['reset'];fl.append((r['id'],side,x['length'],x['compatible_with_core'],x['termination']['kind']))
report=f'''# Frozen Eye passage context atlas — October 29, 2026

No readable plaintext appeared or was sought. The full frozen 18-row atlas is complete, with zero catalogue differences. Its observed ciphertext equality patterns do not establish equal plaintext. The complete partial forward/inverse maps, first-occurrence signatures, conflict arrows, clipped 1/2/4/8/12/16/24/32 flank tables, boundaries and cut relationships are in [ATLAS.json](../results/eye_passage_context_atlas_20261029/ATLAS.json); the [specification](../results/eye_passage_context_atlas_20261029/DEFINITIONS.md) fixes definitions and input allowlist.

Lengths, including overlapping entries, are {', '.join(str(k)+': '+str(v) for k,v in sorted(counts.items()))}. Each core-preserving left and right extension terminates at its first adjacent map conflict: 36/36 are zero-length. Independently reset left flanks span 5–22 positions and right flanks 7–15; 36/36 are incompatible with the core. Reset termination is a pattern conflict for 35/36 flanks, and one reaches a body boundary. These are separately reset flanks, not a joint extension, and their lengths cannot be added to the core. The aligned preceding literal suffix is zero in 17 rows and one in one row. Common body-start prefixes are 9, 20 or 24 positions depending on the pair.

## Passage table

Coordinates are zero-based half-open in values[1:]; offset is second start minus first start. Anonymous numbers in the linked atlas are ciphertext labels, not inferred letters.

{m.report(o)}
## Context termination table

{chr(10).join(extra)}

Each common-prefix mismatch/boundary and each preceding suffix's first mismatch is recorded at actual aligned coordinates in the atlas. Each flank table records available source and target lengths separately, used length, clipping, both signatures, reset equality, core compatibility and obstruction. An example is P01, E1 [52,77) and E2 [64,89): the offset is +12 and the 25-position core has 22 distinct labels. All reported arrows are observed partial mappings only; no 83-label permutation is completed.

## Overlap and coverage

The passage-node overlap components are {o['overlap']['components']}. Union endpoint coverage by body is {o['overlap']['unique_endpoint_coverage']}, totaling {o['overlap']['total_unique_endpoint_coverage']} body positions. Intervals from different rows may overlap, so rows and lengths are not independent observations. This is not a fresh census, source-law analysis, localization inference, family weighting, decryption, holdout prediction or recovery-gate credit.

## Pilot, input and validation

Start 20:03:53 UTC, one serial worker and numerical pools one; preparation and pilot freeze at 20:05:51, one input read 20:05:54, continuation freeze 20:06:10, sealed atlas 20:06:13, regeneration 20:06:16 UTC. All are within the 7,200-second awake limit and leave over the 1,200-second delivery reserve. [Pilot](../results/eye_passage_context_atlas_20261029/PILOT.json): 153,811 pairs for ternary lengths 0–5 and binary lengths 0–8; 18-row 1,027-character synthetic carrier, overlap/nesting, empty and boundary, injectivity and repeated-label conflicts, fresh extension, swapped offsets, global relabel and injected context change. The full export, validator, comparator and report path was exercised. Eight omitted/duplicate/coordinate/map/signature/truncation/censor/incomplete mutations were rejected even when their hashes were recomputed. Twice the complete pilot time plus the 1,200-second delivery reserve was forecast before input.

The first pilot failed twice because its intended context change was identical to the periodic original, then intersected another overlapping synthetic core; both were corrected and the complete pilot passed before the initial freeze. The first target attempt loaded the bytes once and verified the expected hash but stopped before computing any passage because the adapter expected `E1` rather than the actual `east1` JSON key. The [initial code](../results/eye_passage_context_atlas_20261029/atlas_initial.py), [initial freeze](../results/eye_passage_context_atlas_20261029/FREEZE.json), and [read receipt](../results/eye_passage_context_atlas_20261029/READ_RECEIPT.json) preserve this error. The name-only adapter was corrected, the full synthetic pilot rerun, and the [continuation freeze](../results/eye_passage_context_atlas_20261029/CONTINUATION_FREEZE.json) recorded before any row computation. The retained identical bytes were used for continuation; source load count remains one. No catalogue, filter or measurement rule was changed.

All 18 maps and endpoints match the step273 export; earlier-body cuts and endpoint masks match. Independent first-occurrence signatures and pairwise equality kernels verify each core and maximal extension; separate interval-set union and graph checks validate coverage/components. Literal slices, clipping, conflict/boundary labels and complete serialized fields were checked. The [seal](../results/eye_passage_context_atlas_20261029/SEAL.json) preceded aggregate reporting, and [validation](../results/eye_passage_context_atlas_20261029/VALIDATION.json) and [regeneration](../results/eye_passage_context_atlas_20261029/REGENERATION.json) passed. The latter is byte-identical and uses only the owned cache, not a second original-file read. A separate [pairwise audit](../results/eye_passage_context_atlas_20261029/INDEPENDENT_AUDIT.json) checks 18 cores, 36 core and 36 reset maximality witnesses, 288 flank table rows and 18 literal contexts. The main validator shares the output constructor for detailed field comparison; independent kernel/maximality and interval checks provide a separate mathematical oracle, not a fully independent implementation of every exported field.

From the repository root, regenerate in a clean owned destination with `rm -rf results/eye_passage_context_atlas_20261029/generated/regenerated && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 results/eye_passage_context_atlas_20261029/atlas.py regen`, then `python3 results/eye_passage_context_atlas_20261029/finalize.py`. This depends on the retained ignored source cache and the pinned step273 mask copy; the [manifest](../results/eye_passage_context_atlas_20261029/GENERATED_MANIFEST.json) records sizes and SHA-256. No original input reread is needed. No private fixture, answer, corpus, other Eye input, live result, game, installation, contact or external research post was used.
'''
(root/'notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md').write_text(report)
files=[]
for f in sorted((P/'generated').rglob('*')):
 if f.is_file():
  b=f.read_bytes();files.append({'path':str(f.relative_to(P)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'regeneration':'See report; uses owned cached bytes only.'},indent=2,sort_keys=True)+'\n')
print('finalized',len(rs),'rows',len(files),'manifest entries')
