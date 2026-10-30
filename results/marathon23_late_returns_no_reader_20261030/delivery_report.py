"""Frozen science renderer plus disclosed post-pilot delivery lookup correction."""
from common import *
import report as frozen_report
import closeout as frozen_closeout

def render(b):
 text=frozen_report.render(b)
 text+='\n## Delivery checker correction\n\nThe first full-replay checker compared its rehearsal numerical aggregate with REHEARSAL.json, which is the prepilot engineering-control summary. Packet bytes, scores and physical replay had already matched; the failure was this receipt-schema comparison. A separate replay_delivery.py corrects only that lookup and verifies the closed rehearsal scores and exact prepilot table; the original checker, study seal, finalizer, gates and all outcomes remain unchanged. The corrected full replay passes, and this final report (including this disclosure) rebuilds identically. [Correction receipt](../results/marathon23_late_returns_no_reader_20261030/DELIVERY_CORRECTION.json).\n'
 return text

def main():
 if '--report-only' in sys.argv:
  p=ROOT/'notes/MARATHON23_LATE_RETURNS_NO_READER_20261030.md';s=render(frozen_report.bundle());p.write_text(s);assert p.read_text()==render(frozen_report.bundle())
  save('REPORT_VALIDATION.json',dict(status='PASS',report=pin(p),full_report_rebuilt_identically=True,frozen_science_renderer=True,delivery_correction_disclosed=True))
 else:
  frozen_closeout.render=render;frozen_closeout.run()
  pending=ROOT/'notes/pending/step386_IDEAS_ROWS.md'
  pending.write_text(pending.read_text().replace('every completed original/null stream was physically replayed with unchanged public source and key pins', 'all originals passed physical replay and all nulls passed their invariants under unchanged public source and key pins'))
if __name__=='__main__':main()
