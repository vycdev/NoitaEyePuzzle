'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),E=require('./engine_corrected.cjs');
const root=path.resolve(__dirname,'../..'), out=path.join(__dirname,'generated');
const [name,n0,ns0]=process.argv.slice(2), n=+n0, ns=+ns0;
const books=['pg1400.txt','pg11940.txt'].map((p,i)=>{let x=fs.readFileSync(path.join(root,'results/near_class_replication_20261025/generated/sources',p),'utf8');let a=x.search(/\*\*\* START OF (?:THE |THIS )?PROJECT GUTENBERG/i),b=x.search(/\*\*\* END OF (?:THE |THIS )?PROJECT GUTENBERG/i);if(a>=0)x=x.slice(x.indexOf('\n',a)+1,b>=0?b:undefined);return x.toUpperCase().replace(i?/[^A-ZÄÖÅ]+/g:/[^A-Z]+/g,' ').trim();});
const alph=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '];
const fd=fs.openSync(path.join(out,name+'.jsonl'),'wx');let started=Date.now();
for(let t=0;t<n;t++){
 const lang=t%2,A=alph[lang].length,r=E.tagged(339,ns,t), text=books[lang],key=E.key(ns+t,A),source=text.slice(r.below(text.length-49+1));const a=Array.from(source.slice(0,49),c=>alph[lang].indexOf(c)),other=Array.from(text.slice(r.below(text.length-25+1)).slice(0,25),c=>alph[lang].indexOf(c));
 if(a.some(x=>x<0)||other.some(x=>x<0))throw Error('alphabet');
 const names=['k0','k1','k2','k3','k4','fixed2','free_text'];
 for(let ci=0;ci<7;ci++){
  let b=a.slice(), positions=ci<=4?E.shuffle(Array.from({length:25},(_,i)=>i+24),r).slice(0,ci):ci===5?[24,32]:[];
  for(let p of positions){let v=r.below(A-1);if(v>=b[p])v++;b[p]=v;}if(ci===6)b.splice(24,25,...other);
  for(const [reader,w] of [['K0',1],['LF3',3],['LF4',4]]){
   let x=E.run(key,a,w),y=E.run(key,b,w), da=E.run(key,x,w,true),db=E.run(key,y,w,true);
   if(JSON.stringify(da)!==JSON.stringify(a)||JSON.stringify(db)!==JSON.stringify(b)||JSON.stringify(E.run(key,da,w))!==JSON.stringify(x)||JSON.stringify(E.run(key,db,w))!==JSON.stringify(y))throw Error('roundtrip');
   const bits=x.map((v,i)=>+(v===y[i])).join('');let rec={rep:t,lang,cell:names[ci],reader,bits,x,y,a,b};rec.sha256=crypto.createHash('sha256').update(JSON.stringify(rec)).digest('hex');fs.writeSync(fd,JSON.stringify(rec)+'\n');
  }
 }
}
fs.closeSync(fd);console.log(JSON.stringify({n,pairs:n*21,seconds:(Date.now()-started)/1000}));
