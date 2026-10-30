'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.join(__dirname,'generated/factory'),d=root+'/results/k0_source_s2_matched_ladder_20261030';
const SOURCE=require(d+'/source.cjs'),TC=require(d+'/tc109.cjs'),E=require(d+'/encoders.cjs'),BASE=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(tag){let i=0,buf=Buffer.alloc(0);return n=>{let x;do{if(buf.length<4){buf=crypto.createHash('sha256').update(`519-partition:${tag}:${i++}`).digest();}x=buf.readUInt32LE(0);buf=buf.subarray(4);}while(x>=Math.floor(4294967296/n)*n);return x%n;};}
function partition(pt,A,trial){let out=pt.map(x=>x.map(()=>-1)),r=rng(519200000+trial);for(let t=0;t<Math.max(...pt.map(x=>x.length));t++){let symbols=ids(A);for(let j=A-1;j>0;j--){let k=r(j+1);[symbols[j],symbols[k]]=[symbols[k],symbols[j]];}let m=new Map();for(let b=0;b<pt.length;b++)if(t<pt[b].length){let a=pt[b][t];if(!m.has(a))m.set(a,symbols[m.size]);out[b][t]=m.get(a);}}return out;}
function forecast(pt,k){let rec=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){let end=0;while(end<Math.min(pt[i].length,pt[j].length)&&pt[i][end]===pt[j][end])end++;let delta=ids(k.deck.length),hits=[];for(let t=0;t<Math.min(pt[i].length,pt[j].length);t++){let a=pt[i][t],b=pt[j][t];if(t>end&&t<=end+64)hits.push(+(delta[k.read[b]]===k.read[a]));let inv=ids(delta.length);k.actions[a].forEach((v,p)=>inv[v]=p);delta=k.actions[b].map(v=>inv[delta[v]]);}rec.push({i,j,end,hits});}return rec;}
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');
for(const q of jobs){let trial=q.trial,p=SOURCE.editedSource({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386});let k=E.key('K0',BASE.key('RA12',TC.makeKey({m:16,level:3,trial,c:.015673386},p.alphabet.length),trial),trial);let ctl=partition(p.pt,p.alphabet.length,trial);let z={...q,book:p.book,pt:p.pt,control:ctl,key:k,forecast:[forecast(p.pt,k),forecast(ctl,k)]};fs.writeSync(fd,JSON.stringify(z)+'\n');}
fs.closeSync(fd);
