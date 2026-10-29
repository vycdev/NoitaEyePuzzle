from common import *
import decisions as D
def prepare():
 clock('Stage1 before theory, controls and pre-draw selection seal')
 old=json.loads((PRIOR/'ACCESS.json').read_text());files=set(old['files'])
 for n in ['encoders.cjs','source.cjs','tc109.cjs']:files.add(str(PRIOR/n))
 save('ACCESS.json',dict(scope='Exact named synthetic source/code/scalar reads and own paths; historical allowlist retained, no raw Eye/private/excluded step content.',files=sorted(files)))
 # Freeze every scientific file already implemented, plus prior immutable runtime closure.
 prior=json.loads((PRIOR/'STUDY_SEAL.json').read_text());pins=[]
 for p in prior['pins']:
  assert not any('/'+str(i)+'/' in p['path'] for i in [187,256,270,*range(272,280)])
  assert pin(p['path'])==p,'historical input changed';pins.append(p)
 own=[pin(p) for p in sorted(OUT.iterdir()) if p.suffix in ['.py','.cjs','.cpp','.md']]
 D.rehearse('PREDRAW_REHEARSAL.json')
 protocol=dict(namespace=283000000,development=dict(n=8,EN=4,FI=4,start=283010000,cells=ARMS,selection='Keep cells with each of six floor hits >=2/8 and zero doubles; rank by descending median exact paired TB3-minus-arm E8 decrease; take at most2. Ties: grid order k then w. If none eligible record maximum sum of six hit counts, grid order tie break.'),screen=dict(n=16,start=283100000,floors='each >=2/16; zero doubles; published b/C6 within empirical central95; S2 central95 contains66; median E8 below paired TB3'),pilot=dict(n=32,start=283200000,capability='2048 balanced whole-group .10 count-shift resamples; lower95 >=.8; actual tied-score Holm floor on32 fresh calibration groups <.01',test='exact Fraction ties removed; one-sided sign upper tail; Holm over advanced arms; strict alpha .01; retain other271 card/screen checks; no128 main'),mechanism=dict(persistent='unaltered271 RA12 TC8 action key',chart='per-letter fixed prefix-coupled iid uniform unordered within-reservoir transpositions touching >=1 reader; repeated letters reuse tapes; oldest-first pull product; sentinels identity; k swaps per letter; chart discarded',guard='unaltered271 ephemeral exclusion, lowest numeric nonreader spare'),source='unaltered271 source.cjs armA+BE3; edit namespace271 retained; fresh namespace283 source/key trial IDs; nine pinned books; shared exact plaintext and inherited key per group',controls=dict(all_packets='physical inverse-location decode and re-encrypt',subset='first1EN+1FI per cell independent lag/E8/S2/b/C6',baseline_conflict='271 RA12 core is8 swaps, frozen TB3-S0 is16. Keep both: SP0 versus TB8 is true chart-zero control; SP0 versus historical TB3 separately measured, cannot be assumed equal. Never redefine frozen TB3 or hide this requested-control failure.'),theory_scope='exact recurrence conditional on full keys/history/source; exact uniform toy tape census and length-only18-passage functional, not a parameter-only83-site forecast',prior_pins=pins,own_pins=own,technical_blinding=False)
 assert not (OUT/'PROTOCOL.json').exists();save('PROTOCOL.json',protocol);save('SELECTION_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol=pin(OUT/'PROTOCOL.json'),rehearsal=pin(OUT/'PREDRAW_REHEARSAL.json')))
 clock('Stage1 pre-draw selection seal checkpoint')
if __name__=='__main__':prepare()
