from common870 import *
def run():
 checkpoint('admin_before');z=read(D/'MAIN_COMPACT.json');label=z['result']['label'];p=ROOT/'notes/IDEAS.md';text=p.read_text()
 nexttask='Isolate the independent bank, +1 frame and rotating naming on fresh synthetic plants under the frozen bridge detector.'
 daily='\n'.join([
 '## Daily summary — November 2, 2026 (UTC), step870','',
 'We tested whether keeping swaps in one small continuous area helps a candidate cipher reproduce the late matches.',
 'All 128 initial keys built and decoded their artificial messages correctly.',
 'The full comparison covered twenty-four combinations and an existing reference, using balanced English and Finnish texts.',
 'The small swap area improved late matches, while the delayed reader combination produced the largest gains, so the study did not change any family weights.',
 'No readable unknown text appeared, and inherited input and counting issues were documented and corrected before fresh credited trials.',''])
 if text.startswith('## Daily summary'):
  at=text.find('\n<!--');assert at>0;text=text[at:]
 rows=['<!-- step870 k0-arc-bridge -->','## Step870 — K0 short-arc and reader-delay bridge','',
 '|Date / Tier / ID|Question / method|Result / evidence|Scope|','|---|---|---|---|',
 '|2026-11-02 / Tier1 /870-dose|Historical866 realized support size, span and cycles; exact binomial intervals.|Full descriptive dose table and posthoc display buckets retained.|No gate or selection use.|',
 '|2026-11-02 / Tier1 /870-law|K0Q root0 cycle prefix,14F/13N, mandatory P inside; integer constructive conditional frame law.|128/128 built,0caps,131456 independently decoded characters,0doubles; price30.506EN/49.621FI bits under uniform-shuffle prior.|Not finite PRNG seed-image entropy or recovered key bits.|',
 '|2026-11-02 / Tier1 /870-main|24 bridge cells plus I_ARC;1024 paired trials each; selected own nulls512 each.|'+label+'; [Report](K0_ARC_BRIDGE_20261102.md).|Conditional map/sites; no Eye fit or automatic weight/recovery credit.|',
 '|2026-11-02 / Tier1 /870-controls|8 balanced packets/cell/null through final label/report; independent decoder/detector; whole-rule pilot128.|400 fresh rehearsal packets; all required faults rejected; power1.0000/0.9995 at stated alternatives.|Initial nonallowlisted committed topology lookup and closure cap logged; fresh credited draws after fixes.|']
 for a,g in z['groups'].items():
  if not a.endswith('/all'):continue
  q=g['events'];rows.append('|2026-11-02 / Tier1 /870-'+a[:-4]+'|'+str(g['n'])+' synthetic blocks; separate EN/FI and gaps retained.|CMm5 '+str(q['CMm5']['k'])+'; LATE5 '+str(q['LATE5']['k'])+'; S2 median '+str(g['medians']['S2'])+'.|Fresh cohort; no missing-as-zero.|')
 for i,task in enumerate([nexttask,'Derive source-conditioned returns including active original guards.','Replicate on untouched public books and roots.','Quantify finite TC109 seed-image conditioning separately from the shuffle prior.'],1):rows.append('|870-U'+str(i)+' / unstarted|'+task+'|UNBUILT; not started.|No current work or credit.|')
 assert '<!-- step870 k0-arc-bridge -->' not in text
 p.write_text(daily+'\n'+'\n'.join(rows)+'\n\n'+text.lstrip('\n'))
 write(D/'LEDGER.json',dict(label=label,rows=len(rows),daily_sentences=5,next=nexttask));checkpoint('admin_complete',label=label)
def manifest():
 checkpoint('manifest_before');files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=filehash(p),symlink=str(p.readlink()) if p.is_symlink() else None))
 write(D/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),ignored_bulk=True));checkpoint('manifest_complete',files=len(files))
if __name__=='__main__':manifest() if len(sys.argv)>1 and sys.argv[1]=='manifest' else run()
