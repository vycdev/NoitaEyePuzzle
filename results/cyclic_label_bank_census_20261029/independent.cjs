'use strict';
// Pairwise label-index equations, independent of the primary map implementation.
const mod=x=>(x%83+83)%83;
function phase(k,s){if(k.id==='S02')return mod(s.h+s.token);if(k.id==='CH9')return mod(s.h+7*s.last+11*s.second);return mod(s.h)}
function check(k,a,b,d){let pos=new Map(k.L.map((x,i)=>[x,i]));function rel(x,y){return x===-1||y===-1?x===y:mod(pos.get(y)-pos.get(x))===d}let raw=true,bank=a.bank.length===b.bank.length;for(let i=0;i<83;i++)if(!rel(a.raw[i],b.raw[i]))raw=false;for(let i=0;i<a.bank.length;i++)if(!rel(a.bank[i],b.bank[i]))bank=false;return {raw,omit:rel(a.prev,b.prev),bank}}
function ctx(k,a,b){if(k.id==='S02')return true;if(k.id==='S01')return a.queue.length===b.queue.length&&a.queue.every((v,i)=>v===b.queue[i]);return a.last===b.last&&(k.id==='CH8'||a.second===b.second)}
function suffix(v){let last=-1;for(let i=0;i<v.length;i++)if(!v[i])last=i;return last+1===v.length?null:last+1}
function measure(k,a,b){let n=a.length,entry=mod(phase(k,b[0])-phase(k,a[0])),ticks=[];for(let i=0;i<n;i++){let delta=mod(phase(k,b[i])-phase(k,a[i]));ticks.push({delta,fixed:check(k,a[i],b[i],entry),instant:check(k,a[i],b[i],delta),context:ctx(k,a[i],b[i]),token_equal:a[i].token===b[i].token,phase_equal:phase(k,a[i])===phase(k,b[i])})}
 let conf=null;for(let i=0;i<n&&!conf;i++)for(let j=0;j<i;j++)if((a[i].y===a[j].y)!==(b[i].y===b[j].y)){let f=null,r=null;for(let u=0;u<i;u++){if(a[u].y===a[i].y)f={value:b[u].y,at:u};if(b[u].y===b[i].y)r={value:a[u].y,at:u}}conf={at:i,arrow:[a[i].y,b[i].y],prior_forward:f,prior_reverse:r};break}
 let first=null;for(let i=0;i<n;i++)if(!ticks[i].fixed.bank){first=i;break}let ns=null;for(let i=0;i<n;i++){let good=true;for(let j=i;j<n;j++)if(!check(k,a[j],b[j],ticks[i].delta).bank){good=false;break}if(good){ns=i;break}}
 return {entry_delta:entry,first_arrow_conflict:conf,first_bank_failure:first,whole_visited:conf===null,whole_bank:first===null,visited_only:conf===null&&first!==null,context_without_covariance:ticks.some(x=>x.context&&!x.instant.raw),context_without_bank:ticks.some(x=>x.context&&!x.instant.bank),omission_obstruction:ticks.some(x=>x.context&&x.instant.raw&&!x.instant.omit&&!x.instant.bank),context_suffix:suffix(ticks.map(x=>x.context)),instant_raw_suffix:suffix(ticks.map(x=>x.instant.raw)),new_fixed_bank_suffix:ns,ticks}}
module.exports={measure,check,phase};
