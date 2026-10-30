'use strict';
// Execute the byte-identical582 factory, copied with its full named closure.
const path=require('path'),fs=require('fs'),D=__dirname;
const base=D+'/generated/deps/results/queued_reader_tape_grid_20261030';
//582's read allowlist permits jobs in its own copied directory.
const args=process.argv.slice(2),jobPath=base+'/'+path.basename(args[0]);
fs.copyFileSync(args[0],jobPath);
const W=require(base+'/worker582.cjs');W.run(jobPath,args[1],args[2],false);
