"""Lane1 shared ledger; exact pending-row fold, five plain sentences."""
from cs1221_common import *
def fold():
 p=ROOT/'notes/IDEAS.md';text=p.read_text();rows=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  if q.name=='step1216_IDEAS_ROWS.md':continue
  raw=q.read_text();rec=pin(q)
  if raw not in text:text+='\n\n'+raw
  q.unlink();rows.append(rec)
 summary='We are checking which supposed copied passages actually share the same repeated-symbol pattern.\nThe old full-passage assumption rejected all of the latest real-message attempts.\nA rule written before reading the messages will decide which copied cells to keep.\nFresh English and verified Finnish practice books will test the corrected rules.\nNo readable Eye text has appeared, and no new real-message decode has run yet.'
 text='<!-- BEGIN_DAILY_STEP1221 -->\n## Daily summary — November 9, 2026, step 1221\n\n'+summary+'\n<!-- END_DAILY_STEP1221 -->\n\n'+text;p.write_text(text);dump('LEDGER_FOLD1221',dict(utc=utc(),rows=rows))
 (ROOT/'notes/COPYSPAN_20261109.md').write_text('# COPYSPAN — step1221, lane1\n\nStart2026-11-09T06:11:38Z; hard deadline10:11:38Z; closeout reserve starts09:51:38Z. UTC elapsed conservatively measures awake time on this nonsleeping Mac. Two single-thread workers maximum. Launch floor6GiB; stop own children below3GiB. Disk checked every30s including in-process work. All task writes/cache/bulk are in this repository under generated/cs1221. No long job, job-slot access, active lane paths or other-process intervention.\n\nStage0 pins exact old scientific artifacts and hashes Eye/8parents without parsing. The active1216filesystem is untouched: its pinned rule and atlas functions are read from Git objects atad2faa837. Source reservations conservatively inherit the1204–1218union and add1219/1220metadata; Finnish text is checked by content. Pending rows are folded exactly.\n')
 (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**No readable Eye text appeared.** COPYSPAN1221 audits the boundaries and internal consistency of the copied passages assumed by S2, then tests a corrected skeleton with fresh practice books. The prior ISOCOPY decoders recovered their practice texts, but all six real-message calls failed the full-copy pattern check.\n\n[Current report](notes/COPYSPAN_20261109.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: Finish the frozen copied-span audit and corrected-skeleton decoder checks.\n')
 for cmd in ([PY,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']):subprocess.run(cmd,check=True)
if __name__=='__main__':fold()
