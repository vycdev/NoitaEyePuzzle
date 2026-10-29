'use strict';
const fs=require('fs'),path=require('path'),E=require('../engine_corrected.cjs'),{inverse}=require('./location.cjs');
const k=E.key(339000001,27),rng=E.tagged(339000001,'fixture'),pt=Array.from({length:49},()=>rng.below(27)),ct=E.run(k,pt,4),A=27,sp=Array.from({length:83},(_,i)=>i).find(x=>!k.read.includes(x));
function mutant(kind){let d=k.deck.slice(),h=[0,0,0],last=-1,out=[];for(const a of pt){if(kind==='order')d=k.actions[a].map(p=>d[p]);let q=k.read[((h.reduce((x,y)=>x+y,0)-a)%A+A)%A],c=(kind!=='guard'&&d[q]===last)?d[sp]:d[q];out.push(c);if(kind!=='order')d=k.actions[a].map(p=>d[p]);last=c;h.shift();h.push(kind==='history'?(a+1)%A:a);}return out;}
if(JSON.stringify(inverse(k,ct,4).out)!==JSON.stringify(pt))throw Error('clean fixture');let rejected={};
for(const type of ['order','history','guard']){let out=mutant(type),reason='';try{let found=inverse(k,out,4).out;if(JSON.stringify(found)!==JSON.stringify(pt))reason='decoded plaintext differs';}catch(e){reason='illegal face';}if(!reason)throw Error('fault not detected: '+type);rejected[type]=reason;}
const v={fixture:339000001,clean_characters:49,rejected};fs.writeFileSync(path.join(__dirname,'FIXTURE.json'),JSON.stringify(v,null,2)+'\n');console.log(JSON.stringify(v));
