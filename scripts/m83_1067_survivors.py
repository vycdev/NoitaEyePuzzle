"""Forced puzzle text only, with no language ranking or unknown-name guesses."""
from m83_1067_common import *
definitions(ROOT/'scripts/ac1066_readout.py',{'forced'},globals())
definitions(ROOT/'scripts/ac1066_recount.py',{'parse'},globals())
def main():
 clock('stage4_before');records=[];groups=[];eye=read(R/'EYE_CENSUS1067.json')
 for c in [json.loads(v)for v in(G/'CALLS1067.jsonl').read_text().splitlines()]:
  if not c['category'].startswith('census_')or not c['survivor_ids']:continue
  _,candidate,kind=c['category'].split('_',2);p=parse(Path(c['input']['path']).read_text())
  for root in c['survivor_ids']:
   z=forced(p,root);assert z['legal'];records.append(dict(candidate=candidate,kind=kind,entry=c['entry'],root=root,call=c['name'],**z))
 for e in eye['candidates']:
  for kind in ['real','decoy','null']:
   rr=[z for z in records if z['candidate']==e['candidate']and(z['kind'].startswith('null')if kind=='null'else z['kind']==kind)];counts=[v['forced_outside_total']for v in rr]
   groups.append(dict(candidate=e['candidate'],kind=kind,pairs=len(rr),forced_characters=sum(counts),min=min(counts)if counts else None,max=max(counts)if counts else None,per_body=[sum(v['forced_outside_counts'][b]for v in rr)for b in range(9)]))
 write(G/'survivor_readouts.json',records);write(R/'SURVIVORS1067.json',dict(status='NO_SURVIVORS'if not records else'FORCED_READOUTS_ONLY',pairs=len(records),comparison=groups,readouts=records,full=pin(G/'survivor_readouts.json'),synthetic_controls=pin(G/'readout_controls.json'),synthetic_controls_pass=16,readable_forced_text='None: no surviving pairs'if not records else'All verbatim outside-crib readouts included for inspection; no language scorer applied',scope='Only contiguous forced prefixes; an unnamed glyph stops readout. A surviving pair is not a certified complete key.'))
 excess=[v for v in eye['candidates']if v['verdict']=='SURVIVORS_EXCESS']
 if excess:
  write(R/'REQUEST_DRAFT_1067.json',dict(status='UNSUBMITTED',submitted=False,candidates=[v['candidate']for v in excess],prerequisite='Any later fitted naming search must first meet the owner recovery rule on fresh controls at this exact shape.',allowed_real_pairs=[dict(candidate=v['candidate'],entry=v['entry'],root=v['root'])for v in records if v['kind']=='real'and v['candidate']in[e['candidate']for e in excess]]))
 else:write(R/'REQUEST_DRAFT_1067_RECEIPT.json',dict(status='NO_EXCESS_NO_REQUEST',submitted=False,verdicts={v['candidate']:v['verdict']for v in eye['candidates']},reason='No candidate satisfies the frozen survivor-excess rule; no fitted Eye decoder is requested or run.'))
 clock('stage4_complete',surviving_pairs=len(records))
if __name__=='__main__':main()
