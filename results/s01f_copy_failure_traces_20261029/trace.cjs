'use strict';
const fs=require('fs'),crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle', base='/Users/vycdev/code/NoitaEyePuzzle-lane13/results/s01_favoured_face_screen_20261029';
const W=require(root+'/scripts/marathon8b_sampler_20261029.cjs'), E=require(root+'/scripts/marathon8b_encoders_20261029.cjs');
const OPEN=require(root+'/scripts/idea_marathon_5_20261028.cjs').OPEN;
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'), mod=x=>(x%83+83)%83, eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
function codec(k,input,pen,decode=false){let h=k.h,prev=-1,q=[],out=[],trace=[];const F=new Set(k.L.slice(0,41)),pr=[];k.P.forEach((x,i)=>pr[x]=i);
 for(const v of input){let lock=0;for(const z of q)if(z>=0)for(const r of [z,(z+1)%8,(z+7)%8])lock|=1<<r;
 let list=k.P.map((x,i)=>({x,pr:i,lock:(lock>>(x%8))&1,member:F.has(k.L[mod(x+h)])?1:0}));
 for(const z of list)z.score=8*z.pr+pen*(1-z.member);
 let order=[];while(list.length){let best=0;for(let i=1;i<list.length;i++){let a=list[i],b=list[best];if(a.lock<b.lock || a.lock===b.lock&&(a.score<b.score||a.score===b.score&&(a.pr<b.pr||a.pr===b.pr&&a.x<b.x)))best=i;}order.push(list.splice(best,1)[0]);}
 let bank=order.map(z=>k.L[mod(z.x+h)]).filter(y=>y!==prev).slice(0,k.A),a=decode?bank.indexOf(v):v;if(a<0||a>=k.A)throw Error('invalid letter');let y=bank[a];
 trace.push({h,prev,lock,queue:q.slice(),order,bank});out.push(decode?a:y);let route=a%8;q.push(lock&(1<<route)?-1:route);if(q.length>3)q.shift();h=mod(h+k.step[a]);prev=y;
 }return {out,trace};}
function arrows(a,b){let f=new Map(),r=new Map();for(let i=0;i<a.length;i++){let x=a[i],y=b[i];if(f.has(x)&&f.get(x).y!==y)return {prefix:i,contradiction:[f.get(x).i,i],kind:'source'};if(r.has(y)&&r.get(y).x!==x)return {prefix:i,contradiction:[r.get(y).i,i],kind:'target'};f.set(x,{y,i});r.set(y,{x,i});}return {prefix:a.length,contradiction:null,kind:'censored'};}
function brute(a,b){for(let j=0;j<a.length;j++)for(let i=0;i<j;i++)if((a[i]===a[j]&&b[i]!==b[j])||(a[i]!==a[j]&&b[i]===b[j]))return j;return a.length;}
function windows(pt){let out=[];for(let a=0;a<9;a++)for(let b=a+1;b<9;b++)for(let i=0;i<pt[a].length;i++)for(let j=0;j<pt[b].length;j++){if(pt[a][i]!==pt[b][j])continue;
 // Eligible-region maxima may start at either opening boundary even if a
 // preceding opening character agrees. Full maxima touching an opening are controls.
 let eligible=i>=OPEN[a]&&j>=OPEN[b];
 let fullStart=!(i&&j&&pt[a][i-1]===pt[b][j-1]);
 let eligibleStart=eligible&&!(i>OPEN[a]&&j>OPEN[b]&&pt[a][i-1]===pt[b][j-1]);
 if(!eligibleStart&&!(fullStart&&!eligible))continue;
 let n=0;while(i+n<pt[a].length&&j+n<pt[b].length&&pt[a][i+n]===pt[b][j+n])n++;
 if(n>=8)out.push({a,b,i,j,n,opening:!eligibleStart});}
 for(const w of out)w.overlap=out.some(v=>v!==w&&v.opening===w.opening&&[w.a,w.b].some(body=>{let wi=body===w.a?w.i:w.j,vi=body===v.a?v.i:body===v.b?v.j:-1;return vi>=0&&wi<vi+v.n&&vi<wi+w.n;}));return out;}
function witness(k,l,r){let inv=[];k.L.forEach((y,i)=>inv[y]=i);let phi=y=>k.L[mod(inv[y]+r.h-l.h)];let defined=l.bank.map((y,i)=>({letter:i,left:y,mapped:phi(y),right:r.bank[i]}));let reversals=[];let lp=new Map(l.order.map((x,i)=>[x.x,i])),rp=new Map(r.order.map((x,i)=>[x.x,i]));for(let i=0;i<83;i++)for(let j=i+1;j<83;j++){let a=l.order[i],b=l.order[j],ar=r.order.find(z=>z.x===a.x),br=r.order.find(z=>z.x===b.x);if(rp.get(a.x)>rp.get(b.x)&&a.lock===b.lock&&ar.lock===br.lock&&(a.member!==ar.member||b.member!==br.member)){reversals.push({left:[a,b],right:[ar,br],positions:[i,j,rp.get(a.x),rp.get(b.x)]});if(reversals.length===1)break;}if(reversals.length)break;}
 return {phase:[l.h,r.h],previous:[l.prev,r.prev],locks:[l.lock,r.lock],queues:[l.queue,r.queue],bank:defined,bank_equivariant:defined.every(x=>x.mapped===x.right),guard_compatible:l.prev<0&&r.prev<0||l.prev>=0&&r.prev>=0&&phi(l.prev)===r.prev,lock_equal:l.lock===r.lock,queue_equal:eq(l.queue,r.queue),ranking_reversal:reversals[0]||null};}
function main(limit,output){const jobs=JSON.parse(fs.readFileSync(base+'/generated/pilot_jobs.json')), packets=fs.readFileSync(base+'/generated/pilot_packets.jsonl','utf8').trim().split('\n').map(JSON.parse);let trials=[...new Set(jobs.map(x=>x.trial))].slice(0,limit),records=[],stats=[];
 for(const trial of trials){let p=W.totalEye(trial,.6),k=E.key('S01',p.alphabet.length,trial),pair=packets.filter(x=>x.trial===trial),traces={};for(const packet of pair){if(sha(p.pt)!==packet.source_sha||sha(k)!==packet.key_hash)throw Error('identity mismatch');let pen=packet.id==='S01'?0:83;traces[packet.id]=[];for(let b=0;b<9;b++){let x=codec(k,p.pt[b],pen),d=codec(k,packet.S[b],pen,true);if(!eq(x.out,packet.S[b])||!eq(d.out,p.pt[b]))throw Error('codec mismatch');if(!pen&&!eq(x.out,E.codec(k,p.pt[b])))throw Error('original law mismatch');traces[packet.id].push(x.trace);} }
 let ws=windows(p.pt);for(const w of ws){let row={trial,language:pair[0].language,...w,arms:{}};for(const pk of pair){let left=pk.S[w.a].slice(w.i,w.i+w.n),right=pk.S[w.b].slice(w.j,w.j+w.n),v=arrows(left,right);if(v.prefix!==brute(left,right))throw Error('arrow mismatch');v.start=witness(k,traces[pk.id][w.a][w.i],traces[pk.id][w.b][w.j]);if(v.contradiction){let t=v.prefix;v.at_failure=witness(k,traces[pk.id][w.a][w.i+t],traces[pk.id][w.b][w.j+t]);v.absolute=v.contradiction.map(z=>[w.i+z,w.j+z]);}row.arms[pk.id]=v;}records.push(row);}stats.push({trial,language:pair[0].language,windows:ws.length,eligible:ws.filter(w=>!w.opening).length});}
 fs.writeFileSync(output,JSON.stringify({trials:stats,records}));}
if(require.main===module){let [n,out]=process.argv.slice(2);main(+n,out);}
module.exports={codec,arrows,brute,windows,witness};
