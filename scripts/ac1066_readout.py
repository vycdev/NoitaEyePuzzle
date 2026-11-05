"""Deterministic forced text only: no guessed names or language evaluation."""
from ac1066_common import *
def forced(p,root):
 a=p['a'];x,k=divmod(root,a);table=(G/f'tables/A{a}.actions').read_bytes();action=[table[((x*a+k)*a+c)*83:((x*a+k)*a+c+1)*83]for c in range(a)]
 readers=[3*c for c in range(a)]if a<=27 else[83*c//a for c in range(a)]
 q=p.get('q',[-1]*83)[:];owner=[-1]*83
 for glyph,site in enumerate(q):
  if site>=0:
   if owner[site]>=0:return dict(legal=False,fault='given_nonbijective')
   owner[site]=glyph
 decks=[list(range(83))for _ in range(9)];texts=[[]for _ in range(9)];changed=True
 while changed:
  changed=False
  for b in reversed(range(9)):
   while len(texts[b])<len(p['ct'][b]):
    t=len(texts[b]);glyph=p['ct'][b][t];c=None
    if t<len(p['cr'][b]):
     c=p['cr'][b][t];site=decks[b][readers[c]]
     if q[glyph]>=0 and q[glyph]!=site:return dict(legal=False,body=b,position=t,reason='glyph_conflict')
     if owner[site]>=0 and owner[site]!=glyph:return dict(legal=False,body=b,position=t,reason='site_conflict')
     q[glyph]=site;owner[site]=glyph
    elif q[glyph]>=0:
     c=next((j for j,r in enumerate(readers)if decks[b][r]==q[glyph]),None)
     if c is None:return dict(legal=False,body=b,position=t,reason='outside_reader_bank')
    else:break
    texts[b].append(c);decks[b]=[decks[b][v]for v in action[c]];changed=True
 outside=[row[len(cr):]for row,cr in zip(texts,p['cr'])]
 return dict(legal=True,q=q,cursors=list(map(len,texts)),text=texts,outside=outside,forced_outside_counts=list(map(len,outside)),forced_outside_total=sum(map(len,outside)),forced_outside_text=[''.join(ABC[a][c]for c in row)for row in outside],positions=[dict(body=b,start=len(cr),end=len(row))for b,(row,cr)in enumerate(zip(texts,p['cr']))])

def main():
 clock('stage3_readout_before');records=[];checks=[]
 # Synthetic readout soundness: every displayed forced character must agree with
 # the supplied synthetic message, including characters beyond the48letter crib.
 for i,c in enumerate(read(R/'PLANTS1066.json')['cases']):
  p=read(c['packet']['path']);ans=read(c['answer']['path']);p['cr']=[row[:n]for row,n in zip(ans['text'],SHAPE)];root=27*ans['w'][0]+ans['w'][1];z=forced(p,root);assert z['legal'];assert all(row==truth[:len(row)]for row,truth in zip(z['text'],ans['text']))
  checks.append(dict(plant=i,true_root=root,forced_outside_counts=z['forced_outside_counts'],all_forced_characters_correct=True))
 calls=[json.loads(v)for v in(G/'CALLS1066.jsonl').read_text().splitlines()]
 for c in calls:
  if not c['category'].startswith('census_'):continue
  if not c['survivor_ids']:continue
  # Packet parsing is kept separate from the census wrapper implementation.
  from ac1066_recount import parse
  p=parse(Path(c['input']['path']).read_text())
  for root in c['survivor_ids']:
   z=forced(p,root);assert z['legal'];records.append(dict(A=c['A'],kind=c['category'][7:],entry=c['entry'],root=root,keyword=[root//c['A'],root%c['A'],0,0],call=c['name'],**z))
 write(G/'survivor_forced_readouts.json',records)
 summary=[]
 for a in [27,30]:
  for kind in ['real','decoy','null']:
   rr=[z for z in records if z['A']==a and(z['kind'].startswith('null')if kind=='null'else z['kind']==kind)];counts=[z['forced_outside_total']for z in rr]
   summary.append(dict(A=a,kind=kind,pairs=len(rr),forced_outside_total=sum(counts),forced_outside_min=min(counts)if counts else None,forced_outside_max=max(counts)if counts else None,forced_counts_per_body=[sum(z['forced_outside_counts'][b]for z in rr)for b in range(9)]))
 write(R/'SURVIVORS1066.json',dict(status='NO_SURVIVORS'if not records else'FORCED_READOUTS_ONLY',surviving_pairs=len(records),comparison=summary,readouts=records,full_readout=pin(G/'survivor_forced_readouts.json'),synthetic_readout_controls=checks,implementation=pin(ROOT/'scripts/ac1066_readout.py'),scope='Contiguous prefixes reached by deterministic propagation, with cribs removed. Unknown suffixes are never projected. A surviving root is not a proof of a complete legal key.',readable_forced_text='None: no surviving root.'if not records else'Readouts require manual inspection and independent replay; no naming search performed.'))
 if not records:request=dict(status='NO_SURVIVORS_NO_NAMING_REQUEST',submitted=False,reason='Every completed real, decoy and null entry rejects allroots, so no survivor-only naming job exists.')
 else:request=dict(status='UNSUBMITTED_NEEDS_PASSED_P1_NAMING_GATE_FIRST',submitted=False,workers=1,pairs=len(records),prerequisite='Passed freshP1naming gate at exactly48letters before any naming onEye survivors.',native_cap_seconds_per_pair=300,native_ceiling_seconds=300*len(records),price_scope='Conservative historicalP1cap, not a measured successful runtime; true48letter P1development remains1/4 then2/4 at360seconds.',allowed_pairs=[dict(A=z['A'],kind=z['kind'],entry=z['entry'],root=z['root'])for z in records])
 for a in [27,30]:
  path=R/('EYE_CENSUS1066.json'if a==27 else'EYE_CENSUS_A30_1066.json')
  if path.exists():
   e=read(path)
   if e['verdict']=='EYE_PARTIAL':request.setdefault('resume',[]).append(dict(A=a,real_next=e['real']['next_entry'],decoy_next=e['decoy']['next_entry']if e['decoy']else 0,freeze=str(R/('FREEZE1066.json'if a==27 else'FREEZE_A30_1066.json'))))
 write(R/'REQUEST_DRAFT_1066.json',request);clock('stage3_readout_complete',pairs=len(records))
if __name__=='__main__':main()
