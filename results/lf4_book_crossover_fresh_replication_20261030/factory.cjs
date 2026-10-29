'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const root="/Users/vycdev/code/NoitaEyePuzzle-lane8", here=__dirname;
const manifest=JSON.parse(fs.readFileSync(path.join(here,'BOOKS.json')));
for(const v of manifest.paths){const b=fs.readFileSync(v.path);if(b.length!==v.bytes||crypto.createHash('sha256').update(b).digest('hex')!==v.sha256)throw Error('pin '+v.path);}
const trial=Number(process.argv[2]),slot=Number(process.argv[3]);
if(!Number.isSafeInteger(trial)||!Number.isInteger(slot)||slot<0||slot>8)throw Error('invalid arguments');
const R=require(root+'/scripts/related_text_models_20261025.cjs');
const B=require(root+'/scripts/repetition_structure_20261029.cjs');
const P=require(root+'/scripts/fingerprint_catalogue_20261029.cjs');
const books=B.load(), realLoad=B.load;
B.load=()=>new Proxy(books,{get(target,k){return k===String(trial%9)?target[slot]:target[k];}});
// Exact existing P.source body, only the book lookup is parameterized.
let original=P.source.toString();
if(!original.includes('loadBooks()[trial%9]'))throw Error('source definition changed');
original=original.replace('loadBooks()[trial%9]','B.load()[trial%9]');
P.source=Function('R','B','SEED','OPEN','return ('+original+')')(R,B,202610292314,require(root+'/scripts/idea_marathon_5_20261028.cjs').OPEN);
const source=require(root+'/results/marathon18_late_resync_20261029/source.cjs');
const keys=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs');
const base=source.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'305'});
const key8=keys.key('RA12',base.key,trial);
process.stdout.write(JSON.stringify({trial,slot,language:books[slot].language,book:base.book,pt:base.pt,key16:base.key,key8,source_hash:base.source_hash,structural_attempts:base.structural_attempts,rejections:base.rejections,rejected_plans:base.rejected_plans,edits:base.edits,baseline_events:base.baseline_events,S:base.S})+'\n');
