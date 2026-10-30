'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.join(__dirname,'generated/factory'),dir=root+'/results/k0_source_s2_matched_ladder_20261030';
const SRC=require(dir+'/source.cjs'),TC=require(dir+'/tc109.cjs'),K=require(dir+'/encoders.cjs'),LF=require('./encoders.cjs'),BASE=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs'),D=require(root+'/scripts/marathon8b_detector_20261029.cjs'),B=require(root+'/scripts/repetition_structure_20261029.cjs');
function random(seed){let c=0,b=Buffer.alloc(0),p=0;return n=>{let lim=Math.floor(4294967296/n)*n,x;do{if(p+4>b.length){b=crypto.createHash('sha256').update(seed+':'+c++).digest();p=0}x=b.readUInt32LE(p);p+=4}while(x>=lim);return x%n}}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx'),books=B.load();
for(const t of jobs){const base=SRC.editedSource({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386}),original=books[t%9].text,r=random(`569000000:${t}:INDEP`),starts=[];
 const nat=base.pt,indep=nat.map(p=>{let n=p.length-25,s=r(original.length-n+1);starts.push(s);return p.slice(0,25).concat(Array.from(original.slice(s,s+n),x=>base.alphabet.indexOf(x)))});
 const orders=nat.map((p,i)=>{let a=[];for(let s=25;s<p.length;s+=16)a.push(Array.from({length:Math.min(16,p.length-s)},(_,j)=>s+j));return shuffle(a,random(`624:${t}:mask:${i}`)).flat()});
 const core=BASE.key('RA12',TC.makeKey({m:16,level:3,trial:t,c:.015673386},base.alphabet.length),t),keys={K0:K.key('K0',core,t),'LF4-TC6':LF.key('TC6',core,t)};
 let carriers=[];for(const dose of [0,40,60,70,80,90,100]){const masks=orders.map(a=>a.slice(0,Math.floor(dose*a.length/100))),pt=nat.map((p,i)=>{let out=indep[i].slice();for(const j of masks[i])out[j]=p[j];return out});for(const family of ['K0','LF4-TC6']){let key=keys[family],engine=family==='K0'?K:LF,z=pt.map(p=>engine.codec(key,p)),S=z.map(v=>v.out);carriers.push({dose,family,pt,key,S,H:D.detect(S).canonical,guards:z.map(v=>v.guards)})}}
 fs.writeSync(fd,JSON.stringify({trial:t,book:base.book,language:t%9<3?'en':'fi',nat,indep,starts,orders,carriers})+'\n')}
fs.closeSync(fd);
