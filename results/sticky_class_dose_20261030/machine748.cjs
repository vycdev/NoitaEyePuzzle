'use strict';
const fs=require('fs'),crypto=require('crypto'),W=require('./machine740.cjs'),S=require('./source748.cjs'),V=__dirname+'/generated/closure/vendor',O=V+'/results/marathon31_delayed_commit_20261030',Core=require(O+'/core.cjs'),D=require(O+'/detector.cjs'),Null=require(O+'/block_null.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){let n=crypto.createHash('sha256').update(JSON.stringify([748000000,...tags])).digest().readUInt32LE(0);return {below(k){if(k<=0)throw Error('rng');n|=0;n=n+0x6D2B79F5|0;let t=Math.imul(n^n>>>15,1|n);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*k);}};}
function shuffle(a,r){a=a.slice();for(let j=a.length-1;j>0;j--){let k=r.below(j+1);[a[j],a[k]]=[a[k],a[j]];}return a;}
function core(A,trial){return Core.key('RA12',S.TC.makeKey({m:16,level:3,c:.015673386,trial},A),trial);}
function parse(id){const j=id.lastIndexOf('_');return {shape:id.slice(0,j),sigma:Number(id.slice(j+1))/100};}
function key(id,c,A,trial,sigmaOverride=null){
 if(id==='K0'||id==='R_6_3')return W.key(id,c,A,trial);
 const spec=sigmaOverride===null?parse(id):{shape:id,sigma:sigmaOverride},base=W.key('K0',c,A,trial),{shape,sigma}=spec;
 if(sigma===0)return base; // complete key object byte-identical, no metadata appended
 if(!['SHUFFLE_LEAK','READER_SPREAD','SWAP_CROSS'].includes(shape))throw Error('shape');
 const N=base.deck.length,F=base.regionF,B=base.regionN,k={...base,id,read:base.read.slice(),S:base.S.slice()},r=rng('dial',shape,trial),audit={shape,sigma};
 if(shape==='SHUFFLE_LEAK'){
  const x=shuffle(F,r),y=shuffle(B,r),m=Math.round(sigma*F.length);for(let j=0;j<m;j++)[k.S[x[j]],k.S[y[j]]]=[k.S[y[j]],k.S[x[j]]];audit.changed_pairs=m;audit.proposed_pairings=x.slice(0,m).map((a,j)=>[a,y[j]]);
 }else if(shape==='READER_SPREAD'){
  const at=shuffle(ids(A),r),outside=shuffle(B,r),m=Math.round(sigma*A);for(let j=0;j<m;j++)k.read[at[j]]=outside[j];audit.changed_readers=m;audit.selected_letters=at.slice(0,m);audit.selected_sites=outside.slice(0,m);
 }
 const cross=shape==='SWAP_CROSS'?sigma:.015673386,tapes=[],actions=[],attempts=[];
 for(let a=0;a<A;a++){
  let ps,T,U,n=0;const ar=rng('action',shape,trial,a);
  do{if(++n>100000)throw Error('dose rejection cap');T=ids(N);ps=[];
   for(let j=0;j<8;j++){let x=ar.below(N),leak=ar.below(1e9)/1e9<cross,pool=F.includes(x)?(leak?B:F):(leak?F:B),ys=pool.filter(y=>y!==x),y=ys[ar.below(ys.length)];ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}
   U=T.map(p=>k.S[p]);
  }while(k.read.some(p=>U[p]===k.read[a]));
  tapes.push(ps);actions.push(U);attempts.push(n);
 }
 k.tapes=tapes;k.actions=actions;k.core_pairs=tapes;k.core_attempts=attempts;k.spare=ids(N).find(x=>!k.read.includes(x));k.guard_universally_inactive=true;k.dose_audit=audit;
 return k;
}
function dose(k,id){
 if(id==='K0'||id==='R_6_3')return {shape:null,sigma:0,realized:0,measured:0,numerator:0,denominator:1};
 const {shape,sigma}=parse(id),F=k.regionF;let numerator,denominator;
 if(shape==='SHUFFLE_LEAK'){numerator=F.filter(x=>!F.includes(k.S[x])).length;denominator=F.length;}
 else if(shape==='READER_SPREAD'){numerator=k.read.filter(x=>!F.includes(x)).length;denominator=k.read.length;}
 else{numerator=k.tapes.flat().filter(([x,y])=>F.includes(x)!==F.includes(y)).length;denominator=k.tapes.flat().length;}
 return {shape,sigma,realized:numerator/denominator,measured:numerator/denominator,numerator,denominator,attempts:k.core_attempts,changed:shape==='SHUFFLE_LEAK'?k.dose_audit.changed_pairs:shape==='READER_SPREAD'?k.dose_audit.changed_readers:null};
}
function run(jobs,dest,deadline){const fd=fs.openSync(dest,'wx');let timing={base:0,cells:{},nulls:{},blocks:0};
 for(const q of jobs){if(Date.now()/1000>=deadline)throw Error('deadline');let t=performance.now(),b=S.base(q.trial),A=b.alphabet.length,c=core(A,q.trial),source_hash=hash(b.pt);timing.base+=(performance.now()-t)/1000;
  for(const id of q.arms){t=performance.now();let k=key(id,c,A,q.trial),enc=b.pt.map(p=>W.codec(k,p)),out=enc.map(z=>z.out);if(!same(b.pt,out.map(p=>W.codec(k,p,true).out)))throw Error('roundtrip');
   S.R.eq(S.R.PREFIX,out.flatMap((s,i)=>out.slice(i+1).map(a=>S.R.lcp(s,a))));
   const p={trial:q.trial,id,stage:q.stage,control:false,pt:b.pt,S:out,H:D.detect(out).H,key:k,key_hash:hash(k),source_hash,book:b.book,language:q.trial%9<3?'en':'fi',guards:enc.reduce((a,z)=>a+z.guards,0),selected_guards:enc.reduce((a,z)=>a+z.selected_guards,0),output_class_F:c.regionF.map(x=>c.deck[x]),dose:dose(k,id)};
   fs.writeSync(fd,JSON.stringify(p)+'\n');timing.cells[id]=(timing.cells[id]||0)+(performance.now()-t)/1000;
   if(q.null){t=performance.now();const n=Null.draw(p),np={trial:q.trial,id:id+'_NULL',parent_id:id,stage:q.stage,control:true,S:n.S,H:D.detect(n.S).H,null_receipt:n.null_receipt,book:p.book,language:p.language,source_hash,key_hash:p.key_hash,guards:0,selected_guards:0,output_class_F:p.output_class_F,dose:p.dose};fs.writeSync(fd,JSON.stringify(np)+'\n');timing.nulls[id]=(timing.nulls[id]||0)+(performance.now()-t)/1000;}
  }
  timing.blocks++;if(timing.blocks%32===0)process.stderr.write(JSON.stringify({done:timing.blocks,total:jobs.length})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dest+'.TIMING.json',JSON.stringify(timing));return timing;
}
function keys(jobs,dest){const fd=fs.openSync(dest,'wx');for(const q of jobs){const c=core(q.A,q.trial);for(const id of q.arms){const k=key(id,c,q.A,q.trial);fs.writeSync(fd,JSON.stringify({trial:q.trial,id,A:q.A,key:k,key_hash:hash(k),dose:dose(k,id)})+'\n');}}fs.closeSync(fd);}
function frequencies(dest){const rows={};for(const lang of ['en','fi']){const b=S.Books.load().find(b=>b.language===lang),counts=ids(b.alphabet.length).map(()=>0);for(const x of b.text)counts[b.alphabet.indexOf(x)]++;rows[lang]={book:b.book,alphabet:b.alphabet,raw_pin:b.sha256,normalized_characters:b.text.length,counts,pi:counts.map(x=>x/b.text.length)};}fs.writeFileSync(dest,JSON.stringify(rows));}
module.exports={key,core,dose,rng,shuffle,ids,hash,W,S,run};
if(require.main===module){const [mode,src,dst,deadline]=process.argv.slice(2);if(mode==='freq')frequencies(src);else if(mode==='keys')keys(JSON.parse(fs.readFileSync(src)),dst);else run(JSON.parse(fs.readFileSync(src)),dst,+deadline);}
