"""Conservative semantic review preserves the initial scoped-axis record."""
from m102_1181_common import *
rows=read(R/'PROPOSALS1181.json');new={'TABLET16','BELL24','KNIGHT83','CUBE24','TETRIS81','BRAILLE64','JUGGLE20','VORONOI27'}
for x in rows:
 x['classification']='NEW_SCOPED_AXIS' if x['name'] in new else 'EXTENSION'
 if x['name'] in ('ROOKPORT1','RUNOPORT2'):x['text_dependent']='Letter-labelled keyed routing selects the next output coordinate; context is the output suffix. No plaintext-letter reset; only the fixed public start/28/36/copy-start resets.'
write(R/'PROPOSALS_FINAL1181.json',rows)
write(R/'NOVELTY_REVIEW1181.json',dict(initial=pin(R/'NOVELTY1181.json'),final_new_scoped_axes=8,final_extensions=6,new=sorted(new),semantic_correction='Xorshift, runo-class offsets and both arbitrary-bank models are conservatively extensions of PRNG, context-substitution and homophonic primitives. Eight new scoped axes are physical state-order constructions, with older place-change, weaving, board and chart primitives credited; no broad-family or worldwide novelty claim.',evidence='NOVELTY1181 retains exact rg commands and ledger/map lines for every proposal. New denotes the complete physical state plus output-rank axis, not merely a changed constant or a new name.'))
