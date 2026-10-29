// Guarded single authorized read; detector only, no corpus/encoder/scalar imports.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const D=require('./isomorph_selection_matched_20261028.cjs');
const root=path.resolve(__dirname,'..'),out=path.join(root,'results/tracker_onesided_kill_20261029');
const load=n=>JSON.parse(fs.readFileSync(path.join(out,n)));
if(load('PILOT_B.json').status!=='PASS')throw Error('Eye gate closed');
const adapter=load('EYE_ADAPTER_FREEZE.json');
if(adapter.sha256!==crypto.createHash('sha256').update(fs.readFileSync(__filename)).digest('hex'))throw Error('adapter differs');
const dest=process.argv[2];
if(fs.existsSync(dest)||fs.existsSync(path.join(out,'EYE_SEALED.json')))throw Error('already read');
const names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];
const raw=JSON.parse(fs.readFileSync(path.join(root,'data/derived/messages.json'),'utf8')).messages;
const S=names.map(n=>raw[n].values.slice(1)),H=D.detect(S).canonical;
fs.writeFileSync(dest,JSON.stringify({S,H})+'\n',{flag:'wx'});
