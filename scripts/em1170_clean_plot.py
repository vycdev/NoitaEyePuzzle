"""Normalize only generated SVG line-end whitespace for Git delivery."""
from em1170_common import *
p=R/'EM_CONVERGENCE1170.svg'
if p.exists():
 raw=p.read_bytes();original=G/'tmp/EM_CONVERGENCE1170_original.svg'
 if not original.exists():original.write_bytes(raw)
 p.write_text('\n'.join(x.rstrip() for x in raw.decode().splitlines())+'\n')
 meta=read(R/'PLOT1170.json');meta.update(plot=pin(p),original_svg=pin(original),serialization='Only trailing line whitespace removed; path geometry, labels and data unchanged.');write(R/'PLOT1170.json',meta)
