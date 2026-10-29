'use strict';
const fs=require('fs'),readline=require('readline'),path=require('path'),E=require('../engine_corrected.cjs');
function inverse(k,ct,w){let pos=Array(83);k.deck.forEach((v,i)=>pos[v]=i);let h=Array(w-1).fill(0),last=-1,out=[],again=[],spare=Array.from({length:83},(_,i)=>i).find(i=>!k.read.includes(i)),A=k.read.length;
 for(const c of ct){let guard=pos.slice(),lp=last<0?-1:pos[last];if(k.read.includes(lp)){let spareFace=guard.indexOf(spare);guard[last]=spare;guard[spareFace]=lp;}
 let q=k.read.indexOf(guard[c]);if(q<0)throw Error('independent inverse cannot read');let a=w===1?q:((h.reduce((x,y)=>x+y,0)-q)%A+A)%A;out.push(a);let emit=guard.indexOf(k.read[w===1?a:((h.reduce((x,y)=>x+y,0)-a)%A+A)%A]);again.push(emit);
 let inv=Array(83);k.actions[a].forEach((v,i)=>inv[v]=i);pos=pos.map(p=>inv[p]);last=c;if(w>1){h.shift();h.push(a);}
 }return {out,again};}
(async()=>{let name=process.argv[2], ns=+process.argv[3], offset=ns===339010000?128:ns===339100000?2000:(()=>{throw Error('namespace')})(),input=readline.createInterface({input:fs.createReadStream(path.join(__dirname,'../generated/continuation',name+'.jsonl'))}),last=-1,k=null,count=0;for await(const line of input){let x=JSON.parse(line);if(x.rep!==last){last=x.rep;k=E.key(ns+x.rep+offset,x.lang?30:27);}let w={K0:1,LF3:3,LF4:4}[x.reader];for(const [pt,ct] of [[x.a,x.x],[x.b,x.y]]){let v=inverse(k,ct,w);if(JSON.stringify(v.out)!==JSON.stringify(pt)||JSON.stringify(v.again)!==JSON.stringify(ct))throw Error('location replay');}count++;}console.log(JSON.stringify({name,pairs:count,characters:count*98}));})();
