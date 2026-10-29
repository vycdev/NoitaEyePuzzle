'use strict';
const E=require('./encoders.cjs'),ids=E.ids;
function fixtures(){const S=ids(83).map(i=>(i+1)%83),read=ids(5),base={deck:ids(83).reverse(),read,S,regionF:ids(41),regionN:ids(42).map(i=>i+41),pairs:read.map(a=>[[2*a,40+a]]),actions:read.map(a=>{const U=S.slice();[U[2*a],U[40+a]]=[U[40+a],U[2*a]];return U;})};
 const input=ids(48).map(i=>[0,1,4,2,4,3,0,1,4,2,3,4][i%12]);
 return ['ER3','VR','WH2','MIN8'].map(id=>{const key=E.key(id,base,171000001),z=E.codec(key,input,false,true),d=E.codec(key,z.out,true,true);if(JSON.stringify(d.out)!==JSON.stringify(input)||JSON.stringify(d.states)!==JSON.stringify(z.states))throw Error('hand');return {id,key,input,output:z.out,states:z.states,guards:z.guards,resets:z.resets,expiries:z.expiries};});}
module.exports={fixtures};
