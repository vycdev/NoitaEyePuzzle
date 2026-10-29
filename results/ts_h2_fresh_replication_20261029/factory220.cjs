'use strict';
// Shared historical source and key factories only; no historical codec is called.
const fs=require('fs');
const base='/Users/vycdev/code/NoitaEyePuzzle-lane13/results/ts_frame_capability_valid_screen_20261029';
const E=require(base+'/encoders.cjs');
const W=require(base+'/worker.cjs');
const R=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/related_text_models_20261025.cjs');
const TC=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/worker.cjs');
E.setNamespace(220000000);
const ts=JSON.parse(fs.readFileSync(process.argv[2]));const fd=fs.openSync(process.argv[3],'wx');
for(const trial of ts){
 const p=W.source(trial),basekey=TC.makeKey({m:16,level:3,c:.015673386,trial},p.alphabet.length),key=E.key('TS4',basekey,trial),shuffled=E.shuffled(key,trial);
 if(JSON.stringify(p.pt.flatMap((s,i)=>p.pt.slice(i+1).map(t=>R.lcp(s,t))))!==JSON.stringify(R.PREFIX))throw Error('tree');
 if(p.pt.reduce((a,x)=>a+x.length,0)!==1027)throw Error('length');
 for(let a=0;a<basekey.read.length;a++) if(basekey.read.some(p=>basekey.actions[a][p]===basekey.read[a]))throw Error('key rejection law');
 const writes=new Map();for(const ed of p.edits){if(ed.L!==3||ed.at!==ed.fork+1)throw Error('edit');for(const i of ed.members)for(let z=0;z<3;z++)writes.set(i+','+(ed.at+z),ed.tokens[z]);}for(const [k,v] of writes){const [i,j]=k.split(',').map(Number);if(p.pt[i][j]!==v)throw Error('edit overwrite');}
 fs.writeSync(fd,JSON.stringify({trial,pt:p.pt,book:p.book,alphabet:p.alphabet,edits:p.edits,attempts:p.attempts,key_attempts:basekey.attempts,key,shuffled,language:trial%9<3?'en':'fi'})+'\n');
}
fs.closeSync(fd);
