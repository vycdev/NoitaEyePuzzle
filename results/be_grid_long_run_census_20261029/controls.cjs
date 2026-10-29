const {detect}=require('./detector242.cjs');
let x=242000000;function rand(){x=(Math.imul(x,1664525)+1013904223)>>>0;return x%83;}
const S=Array.from({length:9},()=>Array.from({length:310},rand));
// Four separately planted bijections at four offsets for the same pair.
for(let k=0;k<4;k++){let start=20+70*k,offset=3+4*k;for(let t=0;t<30;t++)S[1][start+offset+t]=(S[0][start+t]+31+k)%83;}
// Positive first-mismatch run on a different pair.
for(let t=0;t<5;t++)S[3][t]=S[2][t];S[3][5]=(S[2][5]+1)%83;for(let t=6;t<19;t++)S[3][t]=S[2][t];S[3][19]=(S[2][19]+1)%83;
function offsets(s){let q=detect(s).H.filter(h=>h.i===0&&h.j===1);return [...new Set(q.map(h=>h.offset))].sort((a,b)=>a-b);}
let pos=offsets(S),B=S.map(a=>a.slice());for(let k=0;k<4;k++){let start=20+70*k,offset=3+4*k;for(let t=0;t<30;t++) B[1][start+offset+t]=(t%2)?0:1;}let broken=offsets(B);if(![3,7,11,15].every(z=>pos.includes(z))||broken.some(z=>[3,7,11,15].includes(z)))throw Error(JSON.stringify({pos,broken}));
let d=0;while(S[2][d]===S[3][d])d++;let len=0;while(S[2][d+1+len]===S[3][d+1+len])len++;if(d!==5||len!==13)throw Error('run');console.log(JSON.stringify({d,len,positive_offsets:pos,broken_offsets:broken}));
