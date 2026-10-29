'use strict';
const fs=require('fs'),crypto=require('crypto');
const root='/Users/vycdev/code/NoitaEyePuzzle';
const E=require(root+'/results/marathon19_covariant_forgetting_20261029/encoders.cjs');
const T=require(root+'/results/marathon18_late_resync_20261029/source.cjs');
const D=require(root+'/scripts/marathon8b_detector_20261029.cjs');
const B=require(root+'/results/marathon19_covariant_forgetting_20261029/block_null.cjs');
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('mismatch');};
// Independent direct equality-kernel scan; deliberately does not use detector maps.
function oracle(S,min=24,details=false){const cuts=S.map((x,i)=>Math.max(0,...S.slice(0,i).map(y=>{let k=0;while(k<x.length&&k<y.length&&x[k]===y[k])k++;return k;}))),out=[],candidates=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let off=1-S[i].length;off<S[j].length;off++){
  let lo=Math.max(cuts[i],cuts[j]-off,0,-off),hi=Math.min(S[i].length,S[j].length-off),prev=lo;
  for(let s=lo;s<hi;s++){let end=s;for(;end<hi;end++){let ok=true;for(let t=s;t<end;t++)if((S[i][t]===S[i][end])!==(S[j][t+off]===S[j][end+off])){ok=false;break;}if(!ok)break;}
   if(end>prev){let distinct=new Set(S[i].slice(s,end)).size,ident=0;for(let t=s;t<end;t++)ident+=S[i][t]===S[j][t+off];if(end-s>=min){let accepted=end-s-distinct>=3&&4*ident<=end-s;let c=[i,j,s,end,s+off,end+off];if(accepted)out.push(c);if(details){function witness(pos){if(pos<lo||pos>=hi)return 'boundary';for(let t=s;t<end;t++)if((S[i][t]===S[i][pos])!==(S[j][t+off]===S[j][pos+off]))return [pos,t];throw Error('nonmaximal');}candidates.push({coords:c,distinct,ident,accepted,left:witness(s-1),right:witness(end)});}}prev=end;}
  }
 }return details?{accepted:out,candidates}:out;}
const coords=h=>h.map(x=>[x.i,x.j,x.start,x.end,x.other_start,x.other_end]);
function validate(S,U,H,r){for(let i=0;i<S.length;i++){eq([...S[i]].sort((a,b)=>a-b),[...U[i]].sort((a,b)=>a-b));for(let t=0;t<S[i].length;t++){if(t<=[24,24,24,5,9,5,20,20,20][i]&&S[i][t]!==U[i][t])throw Error('fixed');if(t&&U[i][t]===U[i][t-1])throw Error('double');}}
 for(const h of H)for(const [i,s] of [[h.i,h.start],[h.j,h.other_start]])for(let t=0;t<h.length;t++)if(U[i][s+t]!==r.P[S[i][s+t]])throw Error('block');}
function tax(H,hs){let c={inherited:0,overlap:0,outside:0};for(const h of hs){let same=H.filter(x=>x.i===h.i&&x.j===h.j&&x.offset===h.offset);if(same.some(x=>x.start<=h.start&&x.end>=h.end))c.inherited++;else if(same.some(x=>x.start<h.end&&h.start<x.end))c.overlap++;else c.outside++;}return c;}
function packet(trial,arm,base){const k=E.key(arm,base.key,trial),eng=E.engine(k),S=base.pt.map(p=>{const z=eng.codec(p);eq(eng.codec(z.out,true).out,p);return z.out;});return {trial,id:arm,S,H:D.detect(S).canonical,source_hash:hash(base.pt),base_key_hash:hash(base.key),language:base.language};}
function main(){const dst=process.argv[2],fd=fs.openSync(dst,'wx'),started=Date.now();
for(const trial of [309010000,309010005]){let base=T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'step309'});for(const arm of ['LF4','K0']){let p=packet(trial,arm,base);eq(coords(p.H),oracle(p.S));fs.writeSync(fd,JSON.stringify({kind:'original',...p})+'\n');for(let n=0;n<31;n++){let z=B.draw({...p,id:arm+':309:'+n});validate(p.S,z.S,p.H,z.null_receipt);let H=D.detect(z.S).canonical;eq(coords(H),oracle(z.S));fs.writeSync(fd,JSON.stringify({kind:'null',trial,arm,n,S:z.S,H,tax:tax(p.H,H),receipt:z.null_receipt})+'\n');}process.stderr.write(JSON.stringify({trial,arm,elapsed:(Date.now()-started)/1000})+'\n');}}fs.closeSync(fd);}
module.exports={oracle,coords,validate,tax,packet,hash};
if(require.main===module)main();
