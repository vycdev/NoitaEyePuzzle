'use strict';
const ALL=['AC6','SHORT_RUN','GAP_CV2','HAZARD_3_MINUS_1','EW_CONTRAST','AC4_EXCESS','PATTERN3','CONTEXT3'];
const OPEN=[24,24,24,5,9,5,20,20,20],NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];
function phi(q){return (q[3]+.5)/(q[2]+q[3]+1)-(q[1]+.5)/(q[0]+q[1]+1);}
function values(c,which){const o={},a=c.lags.map(phi);for(const id of which){
 if(id==='AC6')o[id]=a.reduce((s,x)=>s+x,0)/6;
 if(id==='SHORT_RUN'){const n=c.runs.reduce((s,x)=>s+x,0);o[id]=n?(n-c.runs[0])/n:0;}
 if(id==='GAP_CV2')o[id]=c.gaps[0]?c.gaps[0]*c.gaps[2]/c.gaps[1]**2-1:0;
 if(id==='HAZARD_3_MINUS_1')o[id]=(c.haz[1][1]+.5)/(c.haz[1][0]+1)-(c.haz[0][1]+.5)/(c.haz[0][0]+1);
 if(id==='EW_CONTRAST')o[id]=(c.ew[0][1]+.5)/(c.ew[0][0]+1)-(c.ew[1][1]+.5)/(c.ew[1][0]+1);
 if(id==='AC4_EXCESS')o[id]=a[3]-(a[1]+a[2]+a[4]+a[5])/4;
 if(id==='PATTERN3')o[id]=phi(c.pattern);
 if(id==='CONTEXT3')o[id]=(c.context[1]+.5)/(c.context[0]+1);
 }return o;}
function count(S,which=ALL,drop=-1){
 const need=x=>which.includes(x),ac=need('AC6')||need('AC4_EXCESS');
 const c={lags:Array.from({length:6},()=>[0,0,0,0]),runs:Array(12).fill(0),gaps:[0,0,0],haz:[[0,0],[0,0]],ew:[[0,0],[0,0]],pattern:[0,0,0,0],context:[0,0]};
 const pat=x=>((x[0]===x[1])?1:0)+((x[0]===x[2])?2:0)+((x[1]===x[2])?4:0);
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)if(i!==drop&&j!==drop){const n=Math.min(S[i].length,S[j].length);let d=0;while(d<n&&S[i][d]===S[j][d])d++;const r=[];for(let t=d+1;t<n;t++)r.push(+(S[i][t]===S[j][t]));
  if(ac)for(let l=1;l<=6;l++)for(let u=0;u+l<r.length;u++)c.lags[l-1][2*r[u]+r[u+l]]++;
  if(need('SHORT_RUN')){let z=0;for(const b of [...r,0]){if(b)z++;else{if(z>0&&z<=12)c.runs[z-1]++;z=0;}}}
  if(need('GAP_CV2')){let prev=-1;for(let u=0;u<r.length;u++)if(r[u]){if(prev>=0){let g=u-prev;c.gaps[0]++;c.gaps[1]+=g;c.gaps[2]+=g*g;}prev=u;}}
  if(need('HAZARD_3_MINUS_1'))for(let h=0;h<2;h++){const z=[1,3][h];for(let u=0;u+z+1<r.length;u++)if(r[u]&&r.slice(u+1,u+z+1).every(x=>!x)){c.haz[h][0]++;c.haz[h][1]+=r[u+z+1];}}
  if(need('EW_CONTRAST')){const k=i%2!==j%2?0:1;c.ew[k][0]+=r.length;c.ew[k][1]+=r.reduce((s,x)=>s+x,0);}
  if(need('PATTERN3'))for(let t=d+4;t<n;t++){const x=+(pat(S[i].slice(t-3,t))===pat(S[j].slice(t-3,t))),y=+(S[i][t]===S[j][t]);c.pattern[2*x+y]++;}
 }
 if(need('CONTEXT3'))for(let i=0;i<S.length;i++)if(i!==drop){const m=new Map(),s=S[i];for(let t=OPEN[i];t+3<s.length;t++){const tag=s.slice(t,t+3).join(',');for(const v of m.get(tag)||[]){c.context[0]++;c.context[1]+=+(v===s[t+3]);}if(!m.has(tag))m.set(tag,[]);m.get(tag).push(s[t+3]);}}
 return {counts:c,values:values(c,which)};
}
module.exports={ALL,OPEN,NAMES,count,values};
