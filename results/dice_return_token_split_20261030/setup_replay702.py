"""Prepare owned copies of pinned 662 factory files for seed-only replay."""
from pathlib import Path
import shutil
src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
dst=Path(__file__).resolve().parent/'generated/replay'; dst.mkdir(parents=True,exist_ok=True)
names=('worker662.cjs','source.cjs','tc109.cjs','core.cjs','k0.cjs','encoders.cjs','block_null.cjs','machines523.cjs','rail662.cjs','constructions662.cjs','tapes662.cjs','batch662.cjs','detector.cjs','PROTOTYPES.json')
for name in names:
 raw=(src/name).read_text(); raw=raw.replace("path.resolve(__dirname,'../..')", "'/Users/vycdev/code/NoitaEyePuzzle-lane3'"); (dst/name).write_text(raw)
(dst/'replay702.cjs').write_text("""'use strict';
const fs=require('fs'),W=require('./worker662.cjs');
const jobs=JSON.parse(fs.readFileSync(process.argv[2])); let trial=null,base,core;
for(const q of jobs){if(q.trial!==trial){({b:base,core}=W.base(q));trial=q.trial;}const p=W.packet(q,base,core,false); console.log(JSON.stringify(p));}
""")
