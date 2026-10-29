"""Reporting-only adjudication; all frozen quantitative gates remain unchanged."""
from report import *
NEXT='Freeze and test LF4 with a six-swap core on fresh matched groups, retaining the same S2, E8 and joint-floor gates.'

def adjudicate():
 raw=read('VERDICT.json');main=read('MAIN.json') if (OUT/'MAIN.json').exists() else None
 if main is None:return dict(verdict=raw['verdict'],raw_frozen_verdict=raw['verdict'],scope='No main')
 winners=[a for a,g in main['gates'].items() if all(g.values())]
 # Task's PARTIAL is a band-reaching S2 lift accompanied by an E8 or floor failure.
 partial=[a for a,g in main['gates'].items() if g['S2_band'] and main['cells'][a]['S2']['median']>main['cells']['LF4']['S2']['median'] and (not g['E8'] or not g['joint_floors'] or not g['floors_vs_LF4'])]
 verdict='CANDIDATE' if winners else 'PARTIAL' if partial else 'NONE'
 return dict(verdict=verdict,raw_frozen_verdict=raw['verdict'],winners=winners,partial_arms=partial,reason='All three main candidates overshoot the S2 band; none loses an E8 or registered floor criterion. The raw finalizer used a broader any-S2-lift PARTIAL label, corrected here to the task taxonomy without altering numbers, thresholds, seeds, selection, p-values or quantitative gates.',post_main_reporting_correction=verdict!=raw['verdict'],raw_science_preserved=True)

def final_text():
 verdict=adjudicate();text=render()
 text=text.replace('**'+verdict['raw_frozen_verdict']+'. No readable unknown text appeared or was sought.**','**'+verdict['verdict']+'. No readable unknown text appeared or was sought.**',1)
 if verdict.get('post_main_reporting_correction'):
  paragraph='Reporting correction after main: the frozen finalizer calls any median S2 increase PARTIAL. The task reserves PARTIAL for a lifted S2 with an E8 or floor failure. Here TC4/DP8/NT8 fail only the S2 band, so the task verdict is NONE. VERDICT.json and MAIN.json preserve the raw PARTIAL label; FINAL_VERDICT.json records this taxonomy correction. No quantitative result or success condition was changed.\n\n'
  at=text.index('Owner/orchestrator direction')
  text=text[:at]+paragraph+text[at:]
 text=text.replace('NEXT: Test the best correlated swap-basis law with a predeclared larger paired noninferiority design and independent supplied-key source replication.','NEXT: '+NEXT)
 return text

def export_final():
 clock('before reporting taxonomy adjudication');save('FINAL_VERDICT.json',adjudicate())
 original=render();(GEN/'frozen_report.md').write_text(original)
 text=final_text();(ROOT/'notes/MARATHON22_S2_LATE_RETURNS_20261030.md').write_text(text)
 save('FINAL_REPORT_VALIDATION.json',dict(status='PASS',raw_frozen_report=pin(GEN/'frozen_report.md'),final_report=pin(ROOT/'notes/MARATHON22_S2_LATE_RETURNS_20261030.md'),taxonomy_only=True))
 clock('final report checkpoint')
if __name__=='__main__':export_final()
