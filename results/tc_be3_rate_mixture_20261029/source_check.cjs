'use strict';
const root='/Users/vycdev/code/NoitaEyePuzzle-lane2';
const P=require(root+'/scripts/post_divergence_returns_20261029.cjs'),W=require(root+'/scripts/mixing_dial_confirmation_20261029.cjs'),R=require(root+'/scripts/related_text_models_20261025.cjs'),B=require(root+'/scripts/repetition_structure_20261029.cjs'),F=require(root+'/scripts/fingerprint_catalogue_20261029.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);let out=[];
for(let trial=121200000;trial<121200016;trial++){
 const a=W.totalEye(trial,.6),p=P.substitutionSource(trial,12); if(!same(p.pt,F.source(trial,0).pt))throw Error('rate12 background');
 for(const e of a.events)p.pt[e.body].splice(e.at,e.tokens.length,...e.tokens);if(!same(p.pt,a.pt))throw Error('rate12 motifs');
 for(const rate of [0,3,12,30]){const x=P.substitutionSource(trial,rate),y=P.substitutionSource(trial,0),z=W.totalEye(trial,.6);let diff=0;for(let i=0;i<9;i++)for(let t=0;t<x.pt[i].length;t++)diff+=x.pt[i][t]!==y.pt[i][t];for(const e of z.events)x.pt[e.body].splice(e.at,e.tokens.length,...e.tokens);R.eq(x.pt.flatMap((s,i)=>x.pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);out.push({trial,rate,difference_from_zero_background:diff,motifs:z.events.length});}
}
console.log(JSON.stringify(out));
// Hand examples: threshold is strict, and a successful test consumes a letter draw.
for(const [rate,expected] of [[0,[false,false,false,false]],[3,[true,false,false,false]],[12,[true,true,false,false]],[30,[true,true,true,false]]]){const draws=[0,3,12,30].map(x=>x<rate);if(!same(draws,expected))throw Error('percentage threshold');}
