'use strict';
const fs=require('fs'),W=require('./worker621.cjs'), F=W.F, same=W.same;
function check(x,m){if(!x)throw Error(m)}
function verify(k){for(let a=0;a<k.tapes.length;a++){let pairs=k.tapes[a];check(pairs.length===k.dose,'length');check(new Set(pairs.flat()).size===2*k.dose,'disjoint');check(pairs.every(([x,y])=>k.rail.includes(x)===k.rail.includes(y)),'rail');check(pairs.filter(([x])=>k.rail.includes(x)).length===Math.round(20*k.dose/41),'allocation');check(same(pairs,k.pair_orders[a].slice(0,k.dose)),'prefix');let p=F.ids(83);for(const [x,y] of pairs)[p[x],p[y]]=[p[y],p[x]];check(same(p.map(i=>k.S[i]),k.actions[a]),'action');check(k.rail.every(i=>!k.rail.includes(k.actions[a][i])),'bank');}}
let n=0,nest=0,odd=0,flush=0,mutation=[];
for(const A of [27,30]){let prev;for(const d of [3,4,5,6,7,8]){let k=W.key('R_'+d+'_3',{deck:F.ids(83)},A,651900101);verify(k);n+=A;if(prev)for(let a=0;a<A;a++){check(same(prev.tapes[a],k.tapes[a].slice(0,d-1)),'nested');nest++;}prev=k;
if(d%2){let state=W.M.codec(k,[0,1,2,3,4,5,6,7,8,9]);let D=k.deck.slice(),q=[null,null,null],out=[];for(let a of [0,1,2,3,4,5,6,7,8,9]){let shift=q.reduce((s,x)=>s+(x===null?0:x+1),0);out.push(D[2*((a+shift)%41)]);let v=q.shift(),pairs=v===null?[]:k.tapes[v];let P=F.ids(83);for(const [x,y] of pairs)[P[x],P[y]]=[P[y],P[x]];D=P.map(i=>D[k.S[i]]);q.push(a);}check(same(state.out,out),'literal');odd++;}
let L=W.M.codec(k,[0,1,2,3]).state,R=W.M.codec(k,[0,2,1,4]).state;for(let a of [5,6,7]){L=W.M.tick(k,L,a).state;R=W.M.tick(k,R,a).state;}check(same(L.q,R.q),'flush');flush++;
}}
const base=W.key('R_5_3',{deck:F.ids(83)},27,651900101);
for(const name of ['rail','prefix','commit']){const k=JSON.parse(JSON.stringify(base));let caught=false;if(name==='rail'){let x=k.tapes[0].find(p=>k.rail.includes(p[0])), y=k.tapes[0].find(p=>!k.rail.includes(p[0]));[x[0],y[0]]=[y[0],x[0]];}else if(name==='prefix'){k.tapes[0]=k.pair_orders[0].slice(1,6);}else {let s=[1,2,3,4,5,6,7,8],x=W.M.codec(k,s).out, D=k.deck.slice(),q=[null,null,null],y=[];for(let a of s){let v=q.shift();q.push(a);let u=v===null?k.S:k.actions[v];D=u.map(i=>D[i]);let shift=q.reduce((t,z)=>t+(z===null?0:z+1),0);y.push(D[2*((a+shift)%41)]);}caught=!same(x,y);}
if(name!=='commit')try{verify(k)}catch(e){caught=true}check(caught,'mutation '+name);mutation.push(name);}
fs.writeFileSync(process.argv[2],JSON.stringify({status:'PASS',bank_actions:n,nesting:nest,odd_literal_traces:odd,queue_flushes:flush,mutations:mutation},null,2)+'\n');
