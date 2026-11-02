"""Delivery-only completion of requested metadata tails and support summaries."""
from common877 import *
if __name__=='__main__':
 geo=read(D/'GEOMETRY.json')['groups'];report=ROOT/'notes/READER_SPLIT_20261102.md';s=report.read_text();addition=['Requested per-support geometry, counted directly from all saved keys:','', '|Cell|realized union median FSL/SB3L|WF linear span median FSL/SB3L|WN linear span median FSL/SB3L|','|---|---:|---:|---:|']
 for c in [f'{i:03b}'for i in range(8)]:
  vals=[]
  for f in ['realized_union','WF_linear','WN_linear']:vals.append('/'.join(str(geo[c+'_'+t]['all'][f]['median'])for t in ['FSL','SB3L']))
  addition.append('|'+c+'|'+'|'.join(vals)+'|')
 addition+=['','Realized union means positions changed by at least one letter action relative to S, after swap cancellations. Spans are reported separately within each canonical S-cycle; full per-letter and shortest circular spans, language splits and guard census are in [GEOMETRY.json](../results/reader_split_20261102/GEOMETRY.json). The inclusive single-packet tails for every requested scalar/bin/gap, including passages and size5 count from allowed committed repeat-map metadata, are in the generated table authenticated by [SINGLE_PACKET_SHARES.json](../results/reader_split_20261102/SINGLE_PACKET_SHARES.json). These requested descriptive supplements do not alter the row values, gates, power, allocation or label.','']
 s=s.replace('Unbuilt follow-ups; none started:', '\n'.join(addition)+'\nUnbuilt follow-ups; none started:')
 s=s.replace('Effects are paired trial-level differences', 'The N factor includes the specified legality rule:101/111 use W, whereas100/110 use K0 per-letter rejection. Their N contrast therefore includes action-prior conditioning as well as rotating names. In001/011, G retains exactly the paired N0 action tapes, so those contrasts isolate naming plus its guard use. The anchor has no K0 dial; use GEOMETRY.json for its14/13 supports rather than the K0-only WF/WN row placeholders.\n\nEffects are paired trial-level differences')
 s=s.replace('NEXT: Replicate the leading reader-factor contrast on public source laws without Eye-derived return sites.', '5. Compare fixed and rotating naming on identical W-admitted action tapes, banks and frames.\n\nNEXT: Compare fixed and rotating naming on identical W-admitted action tapes, banks and frames.')
 report.write_text(s)
 # Refresh task-only generated manifest after the requested supplements.
 x=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not p.is_symlink()and'/cache/'not in str(p)and'/tmp/'not in str(p):x.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(D/'GENERATED_MANIFEST.json',dict(files=x,regeneration='REPRODUCE.md',bulk_ignored=True));checkpoint('supplements_complete')
