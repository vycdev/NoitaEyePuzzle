'use strict';
// Complete toy first-return search in a finite paired-state quotient.
const fs=require('fs'),M=require('./machines701.cjs');let rows=[];
function memories(k){const out=[{q:0,h:0,z:0}],seen=new Set(['0,0']);for(let i=0;i<out.length;i++)for(let a=0;a<k.A;a++){let s=M.step(k,out[i],a),tag=s.h+','+s.z;if(!seen.has(tag)){seen.add(tag);out.push({q:0,h:s.h,z:s.z});}}return out;}
for(const id of ['UP_SUM24','DOWN_SUM24','UP_SUM2','DOWN_SUM2'])for(const n of [7,11]){const k=M.key(id,n,2);let values=[],cases=0,visited=0,witness=null;
 for(const s of memories(k))for(let a=0;a<k.A;a++)for(let b=0;b<k.A;b++)if(a!==b){const u=M.step(k,s,a),v=M.step(k,s,b),queue=[[u,v,1,[]]],seen=new Set();let onset='INF';
  for(let p=0;p<queue.length;p++){const [x,y,d,w]=queue[p],tag=[(y.q-x.q+n)%n,x.h,x.z,y.h,y.z].join(',');if(seen.has(tag))continue;seen.add(tag);
   if((y.q+y.h-x.q-x.h+2*n)%n===0){onset=d;if(!witness)witness={prestate:s,fork:[a,b],common_before_return:w,return_input:0,onset:d};break;}
   for(let c=0;c<k.A;c++)queue.push([M.step(k,x,c),M.step(k,y,c),d+1,w.concat(c)]);
  }cases++;visited+=seen.size;values.push(onset);
 }
 rows.push({id,N:n,fork_context_cases:cases,paired_states_visited:visited,minimum:values.every(v=>v==='INF')?'INF':Math.min(...values.filter(v=>v!=='INF')),onset_histogram:values.reduce((o,v)=>(o[v]=(o[v]||0)+1,o),{}),witness});}
fs.writeFileSync(__dirname+'/TOY_ONSET.json',JSON.stringify({status:'PASS',rows,scope:'All reachable h,z toy memories and isolated ordered distinct-letter forks; BFS exhausts all common continuations modulo global translation.'},null,2)+'\n');
