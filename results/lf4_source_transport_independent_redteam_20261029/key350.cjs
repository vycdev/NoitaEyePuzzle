'use strict';
// Shared, pinned TC109 base and step-271 RA12 eight-swap construction only.
const fs=require('fs'), path=require('path'),crypto=require('crypto');
const here=__dirname,root=path.resolve(here,'../..');
const original=fs.readFileSync.bind(fs);
const pins=JSON.parse(original(path.join(here,'INPUTS.json'),'utf8')).paths;
const allowed=new Set(pins.map(x=>path.resolve(x.path)).concat([path.join(here,'INPUTS.json'),__filename]));
fs.readFileSync=function(p,...rest){if(typeof p==='string'&&!allowed.has(path.resolve(p))&&!path.resolve(p).startsWith('/usr/')&&!path.resolve(p).startsWith('/System/')&&!path.resolve(p).startsWith('/opt/homebrew/'))throw Error('read not allowlisted '+p);return original(p,...rest)};
for(const p of pins){const b=fs.readFileSync(p.path);if(b.length!==p.bytes||crypto.createHash('sha256').update(b).digest('hex')!==p.sha256)throw Error('pin '+p.path);}
const TC=require(path.join(root,'results/marathon18_late_resync_20261029/tc109.cjs'));
const K=require(path.join(root,'results/marathon18_late_resync_20261029/encoders.cjs'));
const trial=Number(process.argv[2]),A=Number(process.argv[3]);
const key=K.key('RA12',TC.makeKey({m:16,level:3,trial,c:.015673386},A),trial);
for(let a=0;a<A;a++){
 let p=Array.from({length:83},(_,i)=>i);
 if(key.core_pairs[a].length!==8)throw Error('eight-swap law');
 for(const [x,y] of key.core_pairs[a]) [p[x],p[y]]=[p[y],p[x]];
 if(p.some((x,i)=>key.S[x]!==key.actions[a][i])||key.read.some(x=>key.actions[a][x]===key.read[a]))throw Error('action law');
}
if(!key.core_pairs.some((pairs,a)=>JSON.stringify(pairs)!==JSON.stringify(key.pairs[a].slice(0,8))))throw Error('core tape is a truncation of TC16');
if(key.core_attempts.some(x=>x<1))throw Error('invalid rejection attempts');
process.stdout.write(JSON.stringify(key));
