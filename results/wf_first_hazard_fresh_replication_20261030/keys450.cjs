'use strict';
// Frozen before development: WF-D uses hole start 32+a, rather than 32+floor(a/3).
// All other WF11 choices, readers, shuffle, affine deck and orientation bits are inherited.
const K=require('./keys437.cjs');
function power(p,e){if(e<0){p=K.inverse(p);e=-e;}let q=K.ids(p.length);for(let j=0;j<e;j++)q=q.map(x=>p[x]);return q;}
function make(id,A,trial){
 if(id!=='WFD11')return K.make(id,A,trial);
 const k=K.make('WF11',A,trial),T=K.ids(A).map(a=>power(K.geom('WF',83,3*a,1,1),k.choices[a]===0?0:k.choices[a]===1?1:-1));
 k.family='WFD';k.actions=T.map(p=>p.map(x=>k.S[x]));k.tapes=T.map(K.rawtape);k.params.distinct_rule='hole_start=(32+a) mod41; width5';
 if(new Set(k.actions.map(JSON.stringify)).size!==A)throw Error('noninjective WF-D');
 for(let a=0;a<A;a++)if(k.read.some(x=>k.actions[a][x]===k.read[a]))throw Error('WF-D no-double');
 return k;
}
module.exports={...K,make};
