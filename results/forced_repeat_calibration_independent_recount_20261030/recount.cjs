'use strict';
const fs=require('fs'),crypto=require('crypto'),readline=require('readline'), D=require('./comparator.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20], LEVELS=[0,5,10,20,40];
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const canon=H=>H.map(h=>[h.i,h.j,h.start,h.end,h.other_start,h.other_end,h.length,h.strength,h.distinct,h.literal_equalities].join(',')).sort();
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function detect(S){
 const cuts=S.map((s,i)=>Math.max(0,...S.slice(0,i).map(t=>{let n=0;while(n<Math.min(s.length,t.length)&&s[n]===t[n])n++;return n;}))), H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let d=1-S[i].length;d<S[j].length;d++){
  const lo=Math.max(cuts[i],cuts[j]-d,0,-d), hi=Math.min(S[i].length,S[j].length-d);if(hi-lo<24)continue;
  // Last conflicting pair bounds the left edge of the maximal bijective window ending at r.
  const ax=Array(83).fill(-1), ay=Array(83).fill(-1), bx=Array(83).fill(-1), by=Array(83).fill(-1), av=Array(83).fill(-1), bv=Array(83).fill(-1);let left=lo;
  const conflict=(x,y)=>Math.max(av[x]===y?ay[x]:ax[x],bv[y]===x?by[y]:bx[y]);
  for(let r=lo;r<hi;r++){
   const x=S[i][r],y=S[j][r+d];left=Math.max(left,conflict(x,y)+1);
   if(av[x]!==y){ay[x]=ax[x];av[x]=y;}ax[x]=r;
   if(bv[y]!==x){by[y]=bx[y];bv[y]=x;}bx[y]=r;
   if(r<hi-1&&conflict(S[i][r+1],S[j][r+1+d])<left)continue;
   const len=r-left+1;if(len<24)continue;let literal=0;const kinds=new Set();for(let t=left;t<=r;t++){kinds.add(S[i][t]);literal+=S[i][t]===S[j][t+d];}
   const strength=len-kinds.size;if(strength>=3&&literal*4<=len)H.push({i,j,start:left,end:r+1,other_start:left+d,other_end:r+1+d,length:len,strength,distinct:kinds.size,literal_equalities:literal});
  }
 }
 return {cuts,H};
}
function idx(S){let n=0;return S.map(s=>{const a=n;n+=s.length;return a;});}
function measures(p,H,threshold){const base=idx(p.pt), all=new Set(),tru=new Set(),falseS=new Set(),plant=new Set();let equal=0,unequal=0;
 for(const e of p.events||[])for(let x=0;x<e.length;x++){let z=base[e.body]+e.at+x;if(plant.has(z))throw Error('overlap plant');plant.add(z);if(p.pt[e.body][e.at+x]!==e.tokens[x])throw Error('plant mismatch');}
 const accepted=H.filter(h=>h.length*h.strength>=threshold);
 for(const h of accepted)for(let k=0;k<h.length;k++){let a=base[h.i]+h.start+k,b=base[h.j]+h.other_start+k;all.add(a);all.add(b);if(p.pt[h.i][h.start+k]===p.pt[h.j][h.other_start+k]){equal++;tru.add(a);tru.add(b);}else{unequal++;falseS.add(a);falseS.add(b);}}
 const post=s=>[...s].filter(x=>p.pt.some((a,i)=>x>=base[i]+OPEN[i]+1&&x<base[i]+a.length)).length;
 const intersect=(a,b)=>[...a].filter(x=>b.has(x)).length;
 return {all:all.size,post:post(all),plant:plant.size,plant_post:post(plant),equal,unequal,true_endpoints:tru.size,false_endpoints:falseS.size,true_false_overlap:intersect(tru,falseS),true_plant_overlap:intersect(tru,plant),asserted_plant_overlap:intersect(all,plant),passages:accepted.map(h=>[h.i,h.j,h.start,h.end,h.other_start,h.other_end,h.length*h.strength])};
}
function repeats(p){const words=new Map(),bases=idx(p),out=new Set();for(let i=0;i<p.length;i++)for(let t=0;t+4<=p[i].length;t++){const w=p[i].slice(t,t+4).join(',');if(!words.has(w))words.set(w,[]);words.get(w).push([i,t]);}for(const v of words.values())if(v.length>1)for(const [i,t] of v)for(let k=0;k<4;k++)out.add(bases[i]+t+k);return {all:out.size,post:[...out].filter(x=>p.some((s,i)=>x>=bases[i]+OPEN[i]+1&&x<bases[i]+s.length)).length};}
function physical(p){const k=p.key,inv=a=>{let b=[];a.forEach((x,i)=>b[x]=i);if(b.length!==a.length||new Set(a).size!==a.length)throw Error('permutation');return b;},actions=k.actions.map(inv);let count=0;
 for(let i=0;i<p.pt.length;i++){let loc=inv(k.deck),last=-1;for(let t=0;t<p.pt[i].length;t++){const a=p.pt[i][t],c=p.S[i][t];if(loc.indexOf(k.read[a])!==c||k.read.indexOf(loc[c])!==a||c===last||k.read.includes(loc[last]))throw Error('physical');loc=loc.map(x=>actions[a][x]);last=c;count++;}}
 for(let a=0;a<k.read.length;a++)if(k.read.some(s=>k.actions[a][s]===k.read[a]))throw Error('double law');return count;
}
function row(p,compare=true){const det=detect(p.S),ref=D.detect(p.S);if(!eq(det.cuts,ref.cuts)||!eq(canon(det.H),canon(ref.H)))throw Error('detector mismatch '+p.trial);if(compare&&!eq(canon(det.H),canon(p.H)))throw Error('stored mismatch '+p.trial);const chars=physical(p),rep=repeats(p.pt),scores=det.H.map(h=>h.length*h.strength);return {trial:p.trial,level:p.level,language:p.language,chars,max:Math.max(0,...scores),scores,at97:measures(p,det.H,97),at421:measures(p,det.H,421),repeat:rep, H:det.H};}
function assess(rows,threshold){let groups=[];for(const level of LEVELS){let rs=rows.filter(r=>r.level===level), ms=rs.map(r=>threshold===97?r.at97:threshold===421?r.at421:measures(r.packet,r.H,threshold));let nums=ms.map(m=>m.all).sort((a,b)=>a-b),post=ms.map(m=>m.post).sort((a,b)=>a-b);let valid=ms.filter((m,i)=>m.all<=(level?m.plant:rs[i].repeat.all)&&m.post<=(level?m.plant_post:rs[i].repeat.post)).length;groups.push({level,valid,median:(nums[3]+nums[4])/2,post_median:(post[3]+post[4])/2,max:nums[7]});}let z=groups[0].max;return {groups,power10:groups[2].median>z,power20:groups[3].median>z,verdict:groups.some(g=>g.valid<8)?'ESTIMATOR_INVALID':(!(groups[2].median>z&&groups[3].median>z)?'UNPOWERED':'PASS')};}
function repair(rows){const candidates=[97,...new Set(rows.flatMap(r=>r.scores.map(x=>x+1)))].sort((a,b)=>a-b).filter(x=>x>=97);return candidates.find(t=>assess(rows,t).groups.every(g=>g.valid===8));}
function numericalReport(cal,p1,p2){const sorted=cal.map(r=>r.max).sort((a,b)=>a-b), hist={};for(const v of sorted)hist[v]=(hist[v]||0)+1;const rank=sorted[Math.ceil(.99*(sorted.length+1))-1];return {n:sorted.length,rank,threshold:rank+1,exceed:sorted.filter(x=>x>rank).length,hist,repair:repair(p1),pilot1:assess(p1,97),pilot2:assess(p2,421)};}
function prose(v){return `Calibration rank ${v.rank}, acceptance ${v.threshold}, exceedances ${v.exceed}/${v.n}; repair ${v.repair}; first pilot ${v.pilot1.verdict}, second pilot ${v.pilot2.verdict}; second power10 ${v.pilot2.power10}, power20 ${v.pilot2.power20}.`;}
async function readPackets(file, limit=Infinity){const out=[];for await(const line of readline.createInterface({input:fs.createReadStream(file),crlfDelay:Infinity})){if(!line)continue;out.push(JSON.parse(line));if(out.length>=limit)break;}return out;}
module.exports={detect,canon,measures,repeats,physical,row,assess,readPackets,hash,eq,OPEN,LEVELS,repair,numericalReport,prose};
