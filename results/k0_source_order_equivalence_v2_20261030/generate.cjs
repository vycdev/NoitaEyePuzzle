'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.join(__dirname,'generated/factory');
const src=require(root+'/results/k0_source_s2_matched_ladder_20261030/source.cjs'),TC=require(root+'/results/k0_source_s2_matched_ladder_20261030/tc109.cjs'),E=require(root+'/results/k0_source_s2_matched_ladder_20261030/encoders.cjs'),BASE=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs'),D=require(root+'/scripts/marathon8b_detector_20261029.cjs');
const B=require(root+'/scripts/repetition_structure_20261029.cjs'),P=require(root+'/scripts/fingerprint_catalogue_20261029.cjs');
const books=B.load(), pb=P.loadBooks(), originals=books.map(b=>b.text);
function random(seed){let counter=0,buf=Buffer.alloc(0),pos=0;return n=>{let lim=Math.floor(4294967296/n)*n,x;do{if(pos+4>buf.length){buf=crypto.createHash('sha256').update(seed+':'+counter++).digest();pos=0;}x=buf.readUInt32LE(pos);pos+=4;}while(x>=lim);return x%n;};}
function shuffled(a,seed){a=a.slice();const r=random(seed);for(let i=a.length-1;i>0;i--){let j=r(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');
for(const q of jobs){const t=q.trial,b=t%9,original=originals[b];for(const arm of q.arms){const seed=`569000000:${t}:${arm}`;let v=original;if(arm==='WSH')v=shuffled(original.split(' '),seed).join(' ');if(arm==='LSH')v=shuffled(Array.from(original),seed).join('');books[b].text=pb[b].text=v;
 const base=src.editedSource({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386});let starts=[];if(arm==='INDEP'){const r=random(seed);base.pt=base.pt.map(p=>{const len=p.length-25;const start=r(original.length-len+1);starts.push(start);return p.slice(0,25).concat(Array.from(original.slice(start,start+len),x=>base.alphabet.indexOf(x)));});}const k=E.key('K0',BASE.key('RA12',TC.makeKey({m:16,level:3,trial:t,c:.015673386},base.alphabet.length),t),t);const S=base.pt.map(p=>E.codec(k,p).out);const H=D.detect(S).canonical;
 const wordOk=arm!=='WSH'||hash(original.split(' ').sort())===hash(v.split(' ').sort());const letterOk=arm!=='LSH'||hash(Array.from(original).sort())===hash(Array.from(v).sort());if(!wordOk||!letterOk)throw Error('multiset');
 fs.writeSync(fd,JSON.stringify({trial:t,arm,seed,book:base.book,pt:base.pt,key:k,S,H,wordOk,letterOk,starts})+'\n');}books[b].text=pb[b].text=original;}
fs.closeSync(fd);
