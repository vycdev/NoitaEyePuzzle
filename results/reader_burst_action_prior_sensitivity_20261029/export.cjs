'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const {factory}=require('./factory.cjs'),{execute}=require('./physical.cjs');
const root=path.resolve(__dirname,'../..');
const ids=n=>Array.from({length:n},(_,i)=>i);
function tagged(...tags){let s=crypto.createHash('sha256').update(JSON.stringify(tags)).digest().readUInt32LE();return n=>{s=(s+0x6d2b79f5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return Math.floor(((t^(t>>>14))>>>0)/4294967296*n);};}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const books=['pg1400.txt','pg11940.txt'].map((p,i)=>{let x=fs.readFileSync(path.join(root,'results/near_class_replication_20261025/generated/sources',p),'utf8');let a=x.search(/\*\*\* START OF (?:THE |THIS )?PROJECT GUTENBERG/i),b=x.search(/\*\*\* END OF (?:THE |THIS )?PROJECT GUTENBERG/i);if(a>=0)x=x.slice(x.indexOf('\n',a)+1,b>=0?b:undefined);return x.toUpperCase().replace(i?/[^A-ZÄÖÅ]+/g:/[^A-Z]+/g,' ').trim();});
const alph=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '],names=['k0','k1','k2','k3','k4','fixed2','free_text'],readers=[['K0',1],['LF3',3],['LF4',4]];
function group(ns,t){const lang=t%2,A=alph[lang].length,r=tagged(339,ns,t), text=books[lang],k=factory(ns+t,A);const start=r(text.length-49+1),source=text.slice(start,start+49),otherStart=r(text.length-25+1),other=text.slice(otherStart,otherStart+25);const a=Array.from(source,c=>alph[lang].indexOf(c)),otherA=Array.from(other,c=>alph[lang].indexOf(c));if(a.some(x=>x<0)||otherA.some(x=>x<0))throw Error('alphabet');
 const cells=[];for(let ci=0;ci<7;ci++){let b=a.slice(),positions=ci<=4?shuffle(ids(25).map(x=>x+24),r).slice(0,ci):ci===5?[24,32]:[];for(const p of positions){let v=r(A-1);if(v>=b[p])v++;b[p]=v;}if(ci===6)b.splice(24,25,...otherA);cells.push({name:names[ci],b,positions});}
 const rows=[];for(const cell of cells)for(const [reader,w] of readers)for(const prior of ['wrong','core']){let x=execute(k[prior],a,w),y=execute(k[prior],cell.b,w);rows.push({cell:cell.name,reader,prior,x:x.out,y:y.out,guards:x.guards+y.guards});}
 return {ns,rep:t,lang,source_start:start,other_start:otherStart,a,cells,rows};}
if(require.main===module){const [out,ns,n]=process.argv.slice(2),fd=fs.openSync(out,'wx');let ts=Date.now();for(let i=0;i<+n;i++){fs.writeSync(fd,JSON.stringify(group(+ns,i))+'\n');if((i+1)%100===0)process.stderr.write(`${i+1}/${n}\n`);}fs.closeSync(fd);console.log(JSON.stringify({n:+n,seconds:(Date.now()-ts)/1000}));}
module.exports={group};
