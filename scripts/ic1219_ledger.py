"""Lane1 shared-ledger updates with exact pending-row preservation."""
from ic1219_common import *
def node(id,title,observed,evidence,status='inconclusive'):
 return dict(id=id,parent='stateful',kind='test',status=status,title=title,rule='Only the recorded finite puzzle design and framing.',observed=observed,limits='No broad cipher exclusion or independent signal; caps UNKNOWN; necessary survival is not recovery.',next='Test a distinct mechanism with legal controls and its own gate.',description=title,entryCondition='Committed compact receipts.',revisitWhen='A fresh legal witness or independently justified model change.',evidence=[dict(path=evidence,label='Report')])
def fold():
 clock('ledger_fold');p=ROOT/'notes/IDEAS.md';body=p.read_text();rows=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  step=re.search(r'step(\d+)',q.name)
  if step and int(step[1]) in (1216,1218):
   note=ROOT/('notes/MARATHON108_20261109.md' if step[1]=='1216' else 'notes/CRIBJOB_20261109.md')
   # Only a final closeout/NEXT in a pushed note is a completed step.
   txt=note.read_text() if note.exists() else ''
   if not ('NEXT:' in txt and ('Closeout' in txt or 'Stage4' in txt or 'Stage5' in txt)):
    rows.append(dict(path=str(q.relative_to(ROOT)),status='PENDING_IN_PROGRESS'));continue
  raw=q.read_text();receipt=pin(q)
  if raw not in body:body+='\n\n'+raw
  q.unlink();rows.append(receipt|dict(status='FOLDED_EXACT_BYTES'))
 body=body.replace('JOBCONTRAST1215 is in progress: frozen BEATTY17 root localization and design-legal synthetic contrasts; read-only BASEPRE publication watch. No Eye ciphertext bytes opened or new Eye fits performed.','JOBCONTRAST1215 is complete: BEATTY17 and STERN17 legal controls pass, both gated Eye calls and parents are UNSAT, and COSTAS19 qualification capped. The collected BASEPRE run completed38calls; no readable Eye text appeared.')
 summary='We first audited old research files and removed only the bulk data listed in a published deletion plan.\nThe protected inputs and the recent experiment files were kept.\nWe checked that the new Finnish practice books contain Finnish text.\nThe new puzzle rules will let copied words use different symbol names while keeping their repeated pattern.\nNo new real-message decode has run yet, and no readable Eye text has appeared.'
 body='<!-- BEGIN_DAILY_STEP1219 -->\n## Daily summary — November 9, 2026, step 1219\n\n'+summary+'\n<!-- END_DAILY_STEP1219 -->\n\n'+body;p.write_text(body)
 data=read(ROOT/'data/research-map.json');add=[node('jobcontrast-1215','BEATTY17 and STERN17 contrasts1215','Twenty legal controls SAT; STERN17 gatePASS and EyeUNSAT; EYE_CONTRAST false; COSTAS19 capped before qualification.','notes/JOBCONTRAST_20261109.md'),node('cribjob-1218','Collected BASEPRE and disk-blocked crib pilot1218','38calls verified, two Eye and eight parentsUNSAT; crib pilot0calls below disk floor; no job submitted.','notes/CRIBJOB_20261109.md')]
 for n in add:data['nodes']=[x for x in data['nodes'] if x['id']!=n['id']]+[n]
 write(ROOT/'data/research-map.json',data);dump('LEDGER_FOLD1219',dict(utc=utc(),rows=rows))
 (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**No readable Eye text appeared.** ISOCOPY1219 first frees audited old disk bulk, then tests fixed public body transformations on the 1217 atlas hybrids. Copied plaintext stays identical while its glyph blocks may use different names. Synthetic controls and recovery gates precede any new Eye decode.\n\nThe completed 1215/1218 records are folded: STERN17 passed its gate, both BASEPRE Eye calls and all eight parents were UNSAT, COSTAS19 qualification capped, and the later crib pilot launched no calls below its disk floor.\n\n[ISOCOPY report](notes/ISOCOPY_20261109.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: Complete the frozen isomorphic-copy checks.\n')
 (ROOT/'notes/ISOCOPY_20261109.md').write_text('# ISOCOPY — step1219, lane1\n\nStart2026-11-09T05:39:05Z; hard deadline09:39:05Z, twenty-minute closeout reserve. Conservative UTC elapsed measures awake time on the nonsleeping Mac. At most two single-thread numerical children, disk sampled every30s, launch floor6GiB and own-child stop floor3GiB. Owned bulk/cache/tmp are under generated/ic1219. No other-clone writes, other-process intervention or long job.\n\nStage0 publishes DISK1219_MANIFEST before deletion, preserves all named dependencies and tracked artifacts, and verifies the 1217 model and sealed packet hashes without parsing Eye contents. Fresh source reservations are audited against1204–1218 and checked by language content. Completed1215 and1218 rows are folded exactly;1216 stays pending unless its pushed final note is present. The shell PATH did not contain python; commands use the supplied venv executable explicitly. Initial filename discovery under results was broader than the exact-path rule; no scratch or private/answer content was read or hashed, and subsequent reads use named allowlisted artifacts.\n')
 for cmd in ([PY,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']):subprocess.run(cmd,check=True)
if __name__=='__main__':fold()
