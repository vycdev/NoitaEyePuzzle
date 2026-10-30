'use strict';
const M=require('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/reused611/machines599.cjs');
const assert=require('assert');
const n=83, ids=Array.from({length:n},(_,i)=>i), S=ids.map(i=>(i+1)%n);
const pairs=[[[0,2],[1,82]],[[4,6],[3,5]],[[8,10],[7,9]]];
const actions=pairs.map(ps=>{let t=ids.slice();for(const [a,b] of ps)[t[a],t[b]]=[t[b],t[a]];return t.map(x=>S[x]);});
const seq=[0,1,2,0,1,2];let traces={};
for(let d=0;d<4;d++){
 const key={deck:ids.slice(),d,kind:'RAIL',read:Array.from({length:27},(_,i)=>2*i),guard:false,S,actions};
 let state=M.initial(key),deck=ids.slice(),out=[],used=[];
 for(let j=0;j<seq.length;j++){
  const shift=seq.slice(Math.max(0,j-d),j).reduce((a,b)=>a+b+1,0);
  const index=2*((seq[j]+(d?shift:0))%41), expected=deck[index];
  const old=j<d?-1:seq[j-d], map=old<0?S:actions[old];
  const result=M.tick(key,state,seq[j]);assert.equal(result.value,expected);assert.equal(result.guard,0);
  deck=map.map(p=>deck[p]);assert.deepStrictEqual(result.state.D,deck);state=result.state;out.push(expected);used.push(old<0?'S':old);
 }
 traces[d]={used,out,final_deck:deck};
}
process.stdout.write(JSON.stringify(traces)+'\n');
