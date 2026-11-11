"""Final document/receipt QA for a stopped COPYEND task; no new plants."""
from ce1312_common import *

def main():
    clock('delivery_before')
    # Preserve all preceding facts; replace this task's fact and solver line.
    p=ROOT/'notes/EYE_FACTS.md';s=p.read_text();start=s.index('59. **COPYEND1312');end=s.index('## Constraints for the solver lanes',start)
    fact='''59. **COPYEND1312 — late duplicate stop; no new validated ties.** Forward passed tests equal the existing detector richness score (`n-distinct`), already proved/measured in step 814 and measured in 1085. The literal-term duplicate search missed that synonym; the own fresh helper was stopped and collected after **51/120 plants**. Before recognition, tested-end tails cover **2,592/2,709 (95.68%)** selected and **1,341/1,376 (97.46%)** intersection overextension attributions. No one of six rules reaches 58/60 dev zero-wrong with 30 Eye copy ties. Best provisional rule: tested ends, ≥4 tests and redundant alignment support; **52/60 dev, 45/51 stopped-prefix successes**, with five wrong plants and one unresolved failure; **60 provisional Eye copy ties /841 free classes**. This is not the full fresh test and supplies no new weights. Eyes: **18 windows/515 cell occurrences, 75 forward and 75 reverse passed tests**, 147 cells tested in either direction; tests/window 3–7, untested left/right tail totals 42/44 (ranges 0–15/0–7). The 256 same-body/length random controls per window average **0.076 forward passes**, with **1/4,608 whole-bijection passes**; per-window descriptive likelihood .0039–.0078, not detector-adjusted significance. Six seeds/48 prior scores, 940 Eye repairs, SAFE_TIES 177/51/850, all-law round trips and independent label/graph checks pass; the novelty gate failed. **Lanes 1–2 retain 1311 SAFE_TIES only as existing retractable preferences; no new COPYEND set is released.** Hard ties need a fresh pass; none occurred. No readable Eye text, Eye key fit, decoder or recovery-gate credit. [Report](COPYEND_20261111.md), [duplicate evidence](../results/copyend_1312_20261111/DUPLICATE_STOP.json), [window evidence](../results/copyend_1312_20261111/EYE_EVIDENCE.json), [withheld hand-off](../results/copyend_1312_20261111/EVIDENCE_TIES.json).

'''
    s=s[:start]+fact+s[end:]
    left=s.index('- **COPYEND1312, lanes1–2:**');right=s.index('\n\n',left)+2
    line='''- **COPYEND1312, lanes 1–2:** no new ties or weights are released. The duplicate gate failed late because passed tests equal the already measured richness score; fresh120 stopped at 51 plants. Keep [1311 SAFE_TIES](../results/tietrim_1311_20261111/SAFE_TIES.json) only as existing retractable preferences: **51 copy ties/850 free classes**. Hard copy ties require a fresh pass; none occurred. See fact 59.

'''
    s=s[:left]+line+s[right:];p.write_text(s)
    # The plot is an existing-data closeout, with all cache writes task-local.
    os.environ['MPLCONFIGDIR']=str(G/'cache/matplotlib')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.figure
    save=matplotlib.figure.Figure.savefig
    def saveboth(self,*args,**kwargs):
        save(self,str(G/'TRADEOFF.png'),dpi=140)
        return save(self,*args,**kwargs)
    matplotlib.figure.Figure.savefig=saveboth
    from ce1312_finish import plot
    plot()
    matplotlib.figure.Figure.savefig=save
    original=read(R/'FINAL.json')
    assert original['status']=='STOPPED_OWNER_DUPLICATE_GATE_LATE' and original['completed_fresh']==51
    fresh=[json.loads(x) for x in (G/'fresh.jsonl').read_text().splitlines()]
    for rule in read(R/'FROZEN.json')['rules']:
        rows=[r for r in fresh if r['rule']==rule['name']]
        assert len(rows)==51 and sum(r['countable'] and r['zero_wrong'] for r in rows)==45
        assert sum(not r['countable'] for r in rows)==1
        assert sum(r['countable'] and not r['zero_wrong'] for r in rows)==5
    assert len((ROOT/'notes/COPYEND_20261111.md').read_text().split())<800
    assert not (R/'STAGE3.json').exists()
    for pinrow in read(R/'FROZEN.json')['code_pins']+[read(R/'FROZEN.json')['source_pin']]:assert pin(ROOT/pinrow['path'])==pinrow
    # All retained logs have finished; refresh their hashes after closeout.
    bulk=read(R/'BULK_MANIFEST.json');bulk['files']=[pin(p) for p in sorted(G.iterdir()) if p.is_file() and p.name!='.gitignore'];dump('BULK_MANIFEST',bulk)
    clock('delivery_checkpoint',status='OWNER_DUPLICATE_STOP',fresh_successes=45,completed_fresh=51)
    original['closeout_charged_awake_seconds']=original['charged_awake_seconds']
    original['charged_awake_seconds']=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    original['delivery_implementation_pins']=[pin(p) for p in sorted((ROOT/'scripts').glob('ce1312_*'))]
    dump('FINAL',original)
    dump('DELIVERY',dict(status='CLOSEOUT_READY_FOR_STAGING',no_new_experiments=True,
        report=pin(ROOT/'notes/COPYEND_20261111.md'),facts=pin(ROOT/'notes/EYE_FACTS.md'),
        pending=pin(ROOT/'notes/pending/step1312_IDEAS_ROWS.md'),
        fresh_successes_each_rule=45,fresh_wrong_each_rule=5,fresh_unresolved_each_rule=1,
        frozen_code_pins_unchanged=True,full_fresh120_not_completed=True,
        plot_qa_image=pin(G/'TRADEOFF.png'),artifact_budget='Run on all staged task files before commit.',
        late_error='Initial novelty search missed richness synonym. Reporting-only closeout initially had a reserved-keyword syntax typo, fixed before successful execution; scientific code/settings stayed unchanged.'))

if __name__=='__main__':main()
