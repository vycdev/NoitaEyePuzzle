'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),E=require('../engine_corrected.cjs');
const root=path.resolve(__dirname,'../../..'), out=path.join(__dirname,'../generated/continuation');
const [name,n0,ns0]=process.argv.slice(2), n=+n0, ns=+ns0; const offset=ns===339010000?128:ns===339100000?2000:(()=>{throw Error('namespace')})();
const books=['pg1400.txt','pg11940.txt'].map((p,i)=>{let x=fs.readFileSync(path.join(root,'results/near_class_replication_20261025/generated/sources',p),'utf8');let a=x.search(/\*\*\* START OF (?:THE |THIS )?PROJECT GUTENBERG/i),b=x.search(/\*\*\* END OF (?:THE |THIS )?PROJECT GUTENBERG/i);if(a>=0)x=x.slice(x.indexOf('\n',a)+1,b>=0?b:undefined);return x.toUpperCase().replace(i?/[^A-ZÄÖÅ]+/g:/[^A-Z]+/g,' ').trim();});
const alph=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '];
function trace(k,a,b,w,x,y){let d=k.deck.slice(),e=d.slice(),h=Array(w-1).fill(0),j=h.slice(),fl=-1,fr=-1,A=k.read.length,sp=Array.from({length:83},(_,i)=>i).find(i=>!k.read.includes(i));for(let t=0;t<a.length;t++){let q=k.read[w===1?a[t]:((h.reduce((u,v)=>u+v,0)-a[t])%A+A)%A],r=k.read[w===1?b[t]:((j.reduce((u,v)=>u+v,0)-b[t])%A+A)%A],delta=e.map(v=>d.indexOf(v)),vl=d.indexOf(fl),vr=d.indexOf(fr),left=q===vl?sp:q,right=delta[r]===vr?delta[sp]:delta[r];if((left===right)!==(x[t]===y[t]))throw Error('guard predicate');d=k.actions[a[t]].map(p=>d[p]);e=k.actions[b[t]].map(p=>e[p]);fl=x[t];fr=y[t];if(w>1){h.shift();h.push(a[t]);j.shift();j.push(b[t]);}}}
const fd=fs.openSync(path.join(out,name+'.jsonl'),'wx');let started=Date.now();
for(let t=0;t<n;t++){
 const lang=t%2,A=alph[lang].length,r=E.tagged(339,ns,t+offset), text=books[lang],key=E.key(ns+t+offset,A),source=text.slice(r.below(text.length-49+1));const a=Array.from(source.slice(0,49),c=>alph[lang].indexOf(c)),other=Array.from(text.slice(r.below(text.length-25+1)).slice(0,25),c=>alph[lang].indexOf(c));
 if(a.some(x=>x<0)||other.some(x=>x<0))throw Error('alphabet');
 const names=['k0','k1','k2','k3','k4','fixed2','free_text'];
 for(let ci=0;ci<7;ci++){
  let b=a.slice(), positions=ci<=4?E.shuffle(Array.from({length:25},(_,i)=>i+24),r).slice(0,ci):ci===5?[24,32]:[];
  for(let p of positions){let v=r.below(A-1);if(v>=b[p])v++;b[p]=v;}if(ci===6)b.splice(24,25,...other);
  for(const [reader,w] of [['K0',1],['LF3',3],['LF4',4]]){
   let x=E.run(key,a,w),y=E.run(key,b,w), da=E.run(key,x,w,true),db=E.run(key,y,w,true);
   if(JSON.stringify(da)!==JSON.stringify(a)||JSON.stringify(db)!==JSON.stringify(b)||JSON.stringify(E.run(key,da,w))!==JSON.stringify(x)||JSON.stringify(E.run(key,db,w))!==JSON.stringify(y))throw Error('roundtrip');
   trace(key,a,b,w,x,y);const bits=x.map((v,i)=>+(v===y[i])).join('');let rec={rep:t,lang,cell:names[ci],reader,bits,x,y,a,b};rec.sha256=crypto.createHash('sha256').update(JSON.stringify(rec)).digest('hex');fs.writeSync(fd,JSON.stringify(rec)+'\n');
  }
 }
}
fs.closeSync(fd);console.log(JSON.stringify({n,pairs:n*21,seconds:(Date.now()-started)/1000}));
