'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'../..');
const E=require(root+'/scripts/marathon8b_encoders_20261029.cjs'), W=require(root+'/scripts/marathon8b_sampler_20261029.cjs'),D=require(root+'/scripts/marathon8b_detector_20261029.cjs'),R=require(root+'/scripts/related_text_models_20261025.cjs');
const old=require(root+'/results/route_lock_followup_20261029/worker.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),mod=x=>(x%83+83)%83,ids=Array.from({length:83},(_,i)=>i);
function codec(k,input,dec=false,penalty=83,independent=false){
 let h=k.h,prev=-1,locks=0,queue=[],out=[],stats={fav:0,denied:0,granted:0,expired:0,ties:0,wraps:0,prev_excluded:0,space:0,lock_order:0,F_crossings:0};
 const pr=[];k.P.forEach((x,i)=>pr[x]=i);const F=new Set(k.L.slice(0,41));
 for(const v of input){
  let order;
  if(!independent)order=ids.slice().sort((x,y)=>Number(!!(locks&(1<<(x%8))))-Number(!!(locks&(1<<(y%8))))||(8*pr[x]+penalty*Number(!F.has(k.L[mod(x+h)])))-(8*pr[y]+penalty*Number(!F.has(k.L[mod(y+h)])))||pr[x]-pr[y]||x-y);
  else {order=[];for(const x of ids){let pos=0;const rank=z=>[(locks>> (z%8))&1,8*pr[z]+penalty*(F.has(k.L[mod(z+h)])?0:1),pr[z],z];const a=rank(x);while(pos<order.length){const b=rank(order[pos]);let cmp=0;for(let j=0;j<4;j++)if(a[j]!==b[j]){cmp=a[j]-b[j];break;}if(cmp<0)break;pos++;}order.splice(pos,0,x);}}
  for(let i=1;i<83;i++){let x=order[i-1],y=order[i];if(((locks>>(x%8))&1)===((locks>>(y%8))&1)&&8*pr[x]+penalty*Number(!F.has(k.L[mod(x+h)]))===8*pr[y]+penalty*Number(!F.has(k.L[mod(y+h)])))stats.ties++;}
  for(let i=1;i<83;i++)if(((locks>>(order[i-1]%8))&1)>((locks>>(order[i]%8))&1))throw Error('lock precedence');stats.lock_order++;
  const bank=order.map(x=>k.L[mod(x+h)]).filter(x=>x!==prev).slice(0,k.A);if(prev>=0)stats.prev_excluded++;
  if(new Set(bank).size!==k.A)throw Error('noninjective');const a=dec?bank.indexOf(v):v;if(a<0||a>=k.A)throw Error('invalid');const y=bank[a];out.push(dec?a:y);stats.fav+=F.has(y);stats.space+=a===k.A-1;
  let route=a%8,denied=!!(locks&(1<<route));stats.denied+=denied;stats.granted+=!denied;queue.push(denied?-1:route);if(queue.length>3){queue.shift();stats.expired++;}locks=0;for(const q of queue)if(q>=0)locks|=(1<<q)|(1<<((q+1)%8))|(1<<((q+7)%8));let next=mod(h+k.step[a]);stats.wraps+=next<h;stats.F_crossings+=ids.some(x=>F.has(k.L[mod(x+h)])!==F.has(k.L[mod(x+next)]));h=next;prev=y;
 }
 return {out,stats};
}
function packet(trial,bias){const p=W.totalEye(trial,.6),k=E.key('S01',p.alphabet.length,trial),S=[],stats=[];
 for(const pt of p.pt){const q=codec(k,pt,false,bias?83:0);S.push(q.out);stats.push(q.stats);R.eq(codec(k,q.out,true,bias?83:0,true).out,pt);if(!bias)R.eq(q.out,E.codec(k,pt));}
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);for(const s of S)for(let i=1;i<s.length;i++)if(s[i]===s[i-1])throw Error('double');
 return {id:bias?'S01F':'S01',trial,S,H:D.detect(S).canonical,key_hash:sha(k),source_sha:sha(p.pt),language:trial%9<3?'en':'fi',book:p.book,stats};}
if(require.main===module){const [mode,src,dst]=process.argv.slice(2);let jobs=JSON.parse(fs.readFileSync(src));const fd=fs.openSync(dst,'wx');for(const q of jobs){let p;if(mode==='replay')p=old.packet(q);else if(mode==='effect'){p=old.packet(q);p.S=p.S.map(body=>{const a=[];for(const v of body){let z=v%41;if(a.length&&z===a[a.length-1])z=41;a.push(z);}return a;});p.H=D.detect(p.S).canonical;}else p=packet(q.trial,q.bias);fs.writeSync(fd,JSON.stringify(p)+'\n');}fs.closeSync(fd);}
module.exports={codec,packet};
