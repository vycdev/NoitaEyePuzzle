"""Post-seal manuscript-only formatting; scientific code and receipts unchanged.

The frozen renderer expects an n field on dist objects; card scalars have no n.
Its four b cells displayed 'missing' despite complete values in PILOT.json.
Keep the original rendering, copy stored numbers, and improve report readability.
"""
from common import *
from run import verify
def main():
    verify();clock('Stage6 before manuscript-only editorial closeout')
    note=ROOT/'notes/MARATHON15_20261029.md';text=note.read_text();original=GEN/'report_frozen_renderer.md';assert not original.exists();original.write_text(text)
    pilot=read('PILOT.json');validation=read('VALIDATION.json');screen=read('SCREEN.json')
    summary=('All three mechanisms preserved the six structure floors, but none passed the Holm3 run-shift gate at .01. '
      'DW/SR/PC mean Lmax shifts were +0.53125/+0.625/−0.28125 ticks, with corrected p=.0819273/.0267559/.891719. '
      'Their maximum observed runs were6/5/4, and none produced a13-run. The fresh128 screen is NOT_RUN under the binding pilot rule; no confirmation was run.')
    marker='Owner/orchestrator step199, lane2.';text=text.replace(marker,summary+'\n\n'+marker,1)
    for a,z in pilot['cells'].items():
        b=z['card']['scalars']['b'];formatted=f'{b["median"]:.6g} [{b["central95"][0]:.6g}, {b["central95"][1]:.6g}]'
        before=f'| pilot/{a} | missing |';assert before in text;text=text.replace(before,f'| pilot/{a} | {formatted} |',1)
    empty='| Model | C/T/O /128 | Card v3 | Cohort-v5 | S2 median[95%] | Lmax median[95%] | Any run≥13 /128 | Reading |\n| --- | --- | --- | --- | --- | --- | ---: | --- |\n'
    if not screen['cells']:text=text.replace(empty,'There are no128-case estimates. In the32-case pilot, all three arms pass card-v3 containment; PC alone passes provisional cohort-v5. These small-cohort containments do not override the failed targeted pilot tests.\n')
    # No statistical quantity is recomputed; this is a compact transcription.
    beginning=text.index('{"all_copied_source_span_witnesses":');ending=text.index('\n\nAll new scientific',beginning)
    text=text[:beginning]+(f'Validation PASS: {validation["packets"]} fresh packets/{validation["roundtrip_characters"]:,} characters roundtrip exactly, with zero doubles; '
      f'{validation["all_copied_source_span_witnesses"]:,} copied-source span maps agree. '
      f'{validation["independent_packets"]} independent physical/scalar packet checks, {validation["independent_run_checks"]} independent full/deleted run checks and {validation["full_seed_replays"]} full seed replays pass. '
      f'Maximum scalar discrepancy {validation["maximum_scalar_error"]:.6g}. Exact checks and key-rejection effort are in VALIDATION.json. Scientific validation ended at17:00:46UTC, about1,123 charged awake seconds after start; closeout stays within the same cap.')+text[ending:]
    text=text.replace('\nNEXT:', '\nEditorial display correction: the frozen renderer printed “missing” for four b cells because card-scalar summaries lack its expected n field. The cells above transcribe the already sealed PILOT.json values; no statistic, selector, result or pinned program changed. The original rendering is preserved in ignored generated/report_frozen_renderer.md; EDITORIAL_ADDENDUM.json records this change.\n\nNEXT:',1)
    note.write_text(text)
    save('EDITORIAL_ADDENDUM.json',dict(status='DISPLAY_ONLY',before=pin(original),after=pin(note),change='Four b cells copied from frozen PILOT.json; add concrete stop summary, remove empty screen table, compact validation paragraph. No scientific recomputation or pinned code change.',scientific_pins_unchanged=True))
    verify();save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()],regeneration='REPRODUCE.md; manuscript-only editorial_closeout.py applies the documented display correction after frozen finalize.py.'))
    clock('Stage6 manuscript-only editorial closeout checkpoint')
if __name__=='__main__':main()
