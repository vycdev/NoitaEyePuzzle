import fs from 'node:fs/promises';
import path from 'node:path';
export const root=path.dirname(new URL(import.meta.url).pathname.replace(/^\/(?:([A-Za-z]:))/,'$1'));
export const data=JSON.parse(await fs.readFile(new URL('messages.json',import.meta.url),'utf8'));
export const csv=(await fs.readFile(new URL('trigrams.csv',import.meta.url),'utf8')).trim().split(/\r?\n/);
const headers=csv[0].split(',');
export const triangles=csv.slice(1).map(l=>Object.fromEntries(l.split(',').map((v,i)=>[headers[i],v])));
export const keys=Object.keys(data.messages);
export const seqs=keys.map(k=>data.messages[k].values);
export function counts(a,n=0){const c=Array(n).fill(0); for(const x of a)c[x]=(c[x]||0)+1;return c;}
export function entropy(a){const c=counts(a);const n=a.length;return c.reduce((s,x)=>x?s-x/n*Math.log2(x/n):s,0);}
export function rng(seed=246813579){return ()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296;};}
export function shuffle(a,rand){a=[...a];for(let i=a.length-1;i>0;i--){let j=Math.floor(rand()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
export function uniformSeq(n,rand,noDoubles=false){let a=[];for(let i=0;i<n;i++){let v;do{v=Math.floor(rand()*83);}while(noDoubles&&v===a[i-1]);a.push(v);}return a;}
export function summarize(a){let b=[...a].sort((x,y)=>x-y);let mean=a.reduce((s,v)=>s+v,0)/a.length;return {n:a.length,mean,sd:Math.sqrt(a.reduce((s,v)=>s+(v-mean)**2,0)/a.length),min:b[0],p025:b[Math.floor(b.length*.025)],median:b[Math.floor(b.length*.5)],p975:b[Math.floor(b.length*.975)],max:b.at(-1)};}
export function empiricalP(actual,controls,tail='high'){let hits=controls.filter(v=>tail==='low'?v<=actual:v>=actual).length;return (hits+1)/(controls.length+1);}
export const out=async(name,result)=>{await fs.writeFile(new URL(name,import.meta.url),JSON.stringify(result,null,2)+'\n');return result;};
