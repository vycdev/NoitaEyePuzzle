'use strict';
const fs=require('fs'),crypto=require('crypto'),P=require('./independent.cjs');
const [mode,ns0,n0,dest]=process.argv.slice(2),ns=Number(ns0),n=Number(n0),root='/Users/vycdev/code/NoitaEyePuzzle/results/near_class_replication_20261025/generated/sources/';
let alph=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '];
let books=['pg1400.txt','pg11940.txt'].map((f,i)=>{let z=fs.readFileSync(root+f,'utf8'),a=z.search(/\*\*\* START OF (?:THE |THIS )?PROJECT GUTENBERG/i),b=z.search(/\*\*\* END OF (?:THE |THIS )?PROJECT GUTENBERG/i);if(a>=0)z=z.slice(z.indexOf('\n',a)+1,b>=0?b:undefined);return z.toUpperCase().replace(i?/[^A-ZÄÖÅ]+/g:/[^A-Z]+/g,' ').trim()});
const fd=mode==='write'?fs.openSync(dest,'wx'):null, input=mode==='verify'?fs.readFileSync(dest,'utf8').trim().split('\n'):null;let line=0, guards=0,unsafe=0;
function packet(o){const s=JSON.stringify(o),hash=crypto.createHash('sha256').update(s).digest('hex'),row=JSON.stringify({o,hash});if(fd!==null)fs.writeSync(fd,row+'\n');else if(input[line]!==row)throw Error('semantic mismatch '+line);line++;}
for(let rep=0;rep<n;rep++){let lang=rep%2,A=alph[lang].length,r=P.tag(339,ns,rep),text=books[lang],start=r(text.length-48),a=Array.from(text.slice(start,start+49),c=>alph[lang].indexOf(c));let pos=r(text.length-24),other=Array.from(text.slice(pos,pos+25),c=>alph[lang].indexOf(c));let key=P.factory(ns+rep,A);
 let ks=['wrong','core'].map(prior=>({read:key.read,deck:key.deck,act:key[prior].out}));
 for(let ci=0;ci<7;ci++){let b=a.slice(),positions=ci<=4?P.perm(Array.from({length:25},(_,i)=>i+24),r).slice(0,ci):ci===5?[24,32]:[];for(let p of positions){let x=r(A-1);b[p]=x+(x>=b[p]);}if(ci===6)b.splice(24,25,...other);
  for(let [reader,w] of [['K0',1],['LF3',3],['LF4',4]]){let outputs=[],gg=[];for(let k of ks){let x=P.gather(k,a,w),y=P.gather(k,b,w),u=P.inverse(k,a,w),v=P.inverse(k,b,w);if(JSON.stringify([x.out,x.states,y.out,y.states])!==JSON.stringify([u.out,u.states,v.out,v.states]))throw Error('physical disagreement');for(let [z,plain] of [[x,a],[y,b]]){if(JSON.stringify(P.gather(k,z.out,w,true).out)!==JSON.stringify(plain))throw Error('decode');}if(ci===0 && JSON.stringify(x.out)!==JSON.stringify(y.out))throw Error('k0 mismatch');outputs.push([x.out,y.out]);gg.push([x.guards,y.guards]);guards+=x.guards+y.guards;}
  packet({rep,lang,unsafe:key.wrong.out.reduce((s,t,i)=>s+ +key.read.some(p=>t[p]===key.read[i]),0),rejects:[key.wrong.attempts.reduce((x,y)=>x+y-1,0),key.core.attempts.reduce((x,y)=>x+y-1,0)],cell:['k0','k1','k2','k3','k4','fixed2','free_text'][ci],reader,a,b,outputs,guards:gg});
  }
 }
 unsafe+=key.wrong.out.reduce((s,t,i)=>s+ +key.read.some(p=>t[p]===key.read[i]),0);
}
if(fd!==null)fs.closeSync(fd);else if(line!==input.length)throw Error('extra or missing lines');console.log(JSON.stringify({mode,ns,n,groups:line,guards,unsafe}));
