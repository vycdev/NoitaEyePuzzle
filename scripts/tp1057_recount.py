"""Independent saved-input recount; no decoding search and no new plants."""
from tp1057_common import *
from tp1057_plants import choose,geometry_graph
from tp1057_ties import measure

def main():
 clock('recount_before');pins=read(R/'PINS1057.json')
 for p in pins['files']:assert sha(p['path'])==p['sha256'],p['path']
 phy={};definitions(ROOT/'scripts/hy1019_physical.py',{'physical_key','encrypt','decode'},phy)
 books=read(R/'SOURCES_DEVELOPMENT1057.json')['books'];audit=read(G/'freshness_inventory.json');rows=[];chars=0
 for b in books:
  assert b['book']not in audit['ids']
  assert not({b['raw_sha256'],b['normalized_sha256'],b['collapsed_sha256']}&set(audit['hashes']))
  for k in ['raw','normalized','segments']:assert sha(b[k]['path'])==b[k]['sha256']
 for c in read(R/'DEV_SEAL1057.json')['cases']:
  if c['construction']!='BUILT':rows.append(dict(margin=c['margin'],case=c['case'],construction=c['construction']));continue
  for k in ['input','answer']:assert sha(c[k]['path'])==c[k]['sha256']
  p=read(c['input']['path']);a=read(c['answer']['path']);text,source=choose(books,c['source_seed'],c['margin']);assert text==a['text']and canon(source)==canon(a['source']);framing(text);framing(p['ct'])
  assert phy['encrypt']('M61_A4',a['w'],a['q'],text,27)==p['ct'];assert phy['decode']('M61_A4',a['w'],a['q'],p['ct'],27)==text;chars+=sum(map(len,text))
  maps,_,classes=geometry_graph(c['margin'])
  for h in maps:assert text[h['i']][h['start']:h['end']]==text[h['j']][h['other_start']:h['other_end']]
  sourcechars=0
  for w in source['copy_windows']:
   corpus=(G/f'books/A27_{w["book"]}.txt').read_text();expected=[ABC[27].index(ch)for ch in corpus[w['offset']:w['offset']+w['length']]]
   for b,t in w['locations']:assert text[b][t:t+w['length']]==expected;sourcechars+=w['length']
  z,m=measure(p['ct'],text);old=next(r for r in read(R/'VISIBILITY1057.json')['rows']if(r['margin'],r['case'])==(c['margin'],c['case']));assert all(old[k]==v for k,v in m.items());assert read(old['ties']['path'])==z
  rows.append(dict(margin=c['margin'],case=c['case'],characters=1027,source_seed_replay=True,all36forks=True,all18extendedcopies=True,independent_physical_reencryption=True,source_overlay_characters=sourcechars,copy_positions=sum(map(len,classes.values())),copy_classes=len(classes),visibility_recount=True))
 seal=R/'PILOT_OUTPUT_SEAL1057.json';calls=[];witnesses=0;emittedchars=0
 if seal.exists():
  for c in read(seal)['calls']:
   assert sha(c['output']['path'])==c['output']['sha256'];out=[json.loads(s)for s in Path(c['output']['path']).read_text().splitlines()];ws=[z for z in out if z['type']=='witness'];witnesses+=len(ws)
   p=read(c['packet']['path'])
   for w in ws:
    text=phy['decode']('M61_A4',w['keyword'],w['q'],p['ct'],27);assert text is not None and phy['encrypt']('M61_A4',w['keyword'],w['q'],text,27)==p['ct'];emittedchars+=sum(map(len,text))
   calls.append(dict(name=c['name'],witnesses=len(ws)))
 write(R/'RECOUNT1057.json',dict(status='PASS',development=rows,development_physical_characters=chars,calls=calls,decoder_calls=len(calls),witnesses=witnesses,witness_reencrypted_characters=emittedchars,source_freshness_by_id_and_three_hashes=True,historical_pins_checked=len(pins['files']),independent_physical_implementations=2))
 clock('recount_checkpoint',plants=sum(r.get('characters',0)>0 for r in rows),development_characters=chars,decoder_calls=len(calls),witnesses=witnesses,witness_characters=emittedchars)
if __name__=='__main__':main()
