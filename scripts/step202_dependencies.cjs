'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path');
require('./repeat_map_20261029.cjs');
require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/worker.cjs');
require('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/worker.cjs');
require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/encoders.cjs');
const pins=Object.keys(require.cache).filter(p=>p!==__filename).sort().map(p=>{const b=fs.readFileSync(p);return {path:p,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')}});
const target='results/self_window_complete_screen_20261029/DEPENDENCY_PINS.json';
if(process.argv[2]==='verify'){const expected=JSON.parse(fs.readFileSync(target));if(JSON.stringify(pins)!==JSON.stringify(expected.pins))throw Error('dependency pins changed');console.log('verified',pins.length,'dependencies');}else fs.writeFileSync(target,JSON.stringify({utc:new Date().toISOString(),pins},null,2)+'\n');
