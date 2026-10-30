'use strict';
const fs=require('fs'),M=require('./machines739.cjs'),W=require('./reference739.cjs');
function trace(p){let k=p.key;return p.pt.map(w=>{let s=null,out=[];for(let v of w){let z=k.kind==='CAGE'?M.codec(k,[v],false,s):W.M.codec(k,[v],false,s);out.push({D:s?s.D:k.deck,a:k.kind==='CAGE'?k.letter_map[v]:v});s=z.state;}return out;});}
function split(p,tt=trace(p)){
 let cats=['neither_closed','one_closed','both_closed_merged','both_closed_distinct'],counts=cats.map(()=>Array(64).fill(0)),equalSource=Array(64).fill(0),den=Array(64).fill(0),survival={};
 for(let m of[1,2,3,5,8,12,27,30])survival[m]=Array(64).fill(0);
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){let d=0;while(d<Math.min(p.S[i].length,p.S[j].length)&&p.S[i][d]===p.S[j][d])d++;if(!d||d===Math.min(p.S[i].length,p.S[j].length))continue;let ci=false,cj=false,seen=[];
 for(let pos=d;pos<Math.min(d+65,p.S[i].length,p.S[j].length);pos++){
 if(pos>d){let lag=pos-d-1;den[lag]++;if(p.S[i][pos]===p.S[j][pos]){let merged=tt[i][pos].D.every((x,k)=>x===tt[j][pos].D[k]);let cat=(!ci&&!cj)?0:ci&&cj?(merged?2:3):1;counts[cat][lag]++;equalSource[lag]+=p.pt[i][pos]===p.pt[j][pos];for(let m of Object.keys(survival))if(!seen.some(a=>a<+m))survival[m][lag]++;}}
 ci=ci||tt[i][pos].a<(p.key.m||1);cj=cj||tt[j][pos].a<(p.key.m||1);seen.push(tt[i][pos].a,tt[j][pos].a);
 }}
 let A=p.key.A||p.key.read.length;let share=p.pt.flat().filter(a=>(p.key.letter_map?p.key.letter_map[a]:a)<(p.key.m||1)).length/1027;
 return {id:p.id,trial:p.trial,language:p.language,share,categories:Object.fromEntries(cats.map((x,i)=>[x,counts[i]])),equalSource,den,survival};
}
if(require.main===module){let out=fs.openSync(process.argv[3],'wx');for(let l of fs.readFileSync(process.argv[2],'utf8').trim().split('\n')){let p=JSON.parse(l);if(['K0','FRAME_PRODUCT_c32','FRAME_SUM_c32','SUFFIX_SHUTTER_c32'].includes(p.id))fs.writeSync(out,JSON.stringify(split(p))+'\n');}fs.closeSync(out);}
module.exports={trace,split};
