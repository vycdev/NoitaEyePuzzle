'use strict';
const assert=require('assert'),{pull,inverse,action}=require('./physics.cjs');
let k={deck:[2,4,1,3,0],read:[0,1],actions:[[2,3,4,0,1],[0,2,1,4,3]]},sigma=[2,4,0,1,3],k2={...k,deck:k.deck.map(x=>sigma[x])};
let tests=0;for(const arm of ['K0','LF4','AS8','EQ8'])for(let w=0;w<1024;w++){let input=Array.from({length:10},(_,i)=>(w>>i)&1),a=pull(k,arm,input),b=inverse(k2,arm,input);assert.deepStrictEqual(b.outputs,a.outputs.map(x=>sigma[x]));for(let i=0;i<input.length;i++){assert.deepStrictEqual(b.trace[i].D,a.trace[i].D.map(x=>sigma[x]));assert.deepStrictEqual(b.trace[i].h,a.trace[i].h);}tests++;}
let h=[0,1,1,0,1,1,0,1],a=0;
// Newest 1 has nearest earlier match at distance 2, not the older distance 3.
assert.deepStrictEqual(action(k,'EQ8',a,h),action(k,'EQ8',a,[0,1,0,1]));
assert.deepStrictEqual(action(k,'EQ8',a,[0,0,0,0,1]),action(k,'EQ8',a,[]));
let ordered={deck:[0,1,2,3,4],read:[0,1],actions:[[1,2,0,3,4],[0,2,3,1,4]]};let xy=ordered.actions[1].map(i=>ordered.actions[0][i]),yx=ordered.actions[0].map(i=>ordered.actions[1][i]);assert.notDeepStrictEqual(xy,yx);assert.deepStrictEqual(pull(ordered,'K0',[0,1]).trace[1].D,xy);assert.deepStrictEqual(inverse(ordered,'K0',[0,1]).trace[1].D,xy);
console.log(JSON.stringify({status:'PASS',tests,history_lengths:[0,7,8,9,10],lf4_previous_faces:'related by same sigma',noncommuting_order:true}));
